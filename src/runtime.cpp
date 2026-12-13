#include "model.hpp"
#include <cerrno>
#include <cstdlib>
#include <cstdio>
#include <sched.h>
#include <atomic>
#include <new>
#include <sys/mman.h>
#include <csignal>
#include <cstring>
#include <poll.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>
#ifdef __QNXNTO__
#include <sys/neutrino.h>
#endif
namespace moirai {
namespace {
using ns=int64_t;
ns now(){timespec t{};if(clock_gettime(CLOCK_MONOTONIC,&t)!=0)throw std::runtime_error("clock_gettime failed");return ns(t.tv_sec)*1000000000+t.tv_nsec;}
timespec ts(ns t){return {static_cast<time_t>(t/1000000000),static_cast<long>(t%1000000000)};}
const char* platform(){
#ifdef __QNXNTO__
 return "qnx-native-pulse";
#else
 return "posix-host";
#endif
}
class Clock {
#ifdef __QNXNTO__
 int chid=-1,coid=-1;timer_t timer{};bool created=false;
#endif
 public:
 Clock(){
#ifdef __QNXNTO__
  chid=ChannelCreate(_NTO_CHF_PRIVATE);require(chid>=0,"ChannelCreate failed");coid=ConnectAttach(0,0,chid,_NTO_SIDE_CHANNEL,0);require(coid>=0,"ConnectAttach failed");struct sigevent ev{};SIGEV_PULSE_INIT(&ev,coid,SIGEV_PULSE_PRIO_INHERIT,_PULSE_CODE_MINAVAIL,0);require(timer_create(CLOCK_MONOTONIC,&ev,&timer)==0,"timer_create failed");created=true;
#endif
 }
 ~Clock(){
#ifdef __QNXNTO__
  if(created) timer_delete(timer);
  if(coid>=0) ConnectDetach(coid);
  if(chid>=0) ChannelDestroy(chid);
#endif
 }
 void wait(ns at){if(now()>=at)return;
#ifdef __QNXNTO__
  itimerspec spec{};spec.it_value=ts(at);require(timer_settime(timer,TIMER_ABSTIME,&spec,nullptr)==0,"timer_settime failed");struct _pulse pulse{};for(;;){int r=MsgReceivePulse(chid,&pulse,sizeof(pulse),nullptr);if(r<0&&errno==EINTR)continue;require(r>=0,"MsgReceivePulse failed");if(pulse.code==_PULSE_CODE_MINAVAIL&&now()>=at)break;}
#else
  timespec target=ts(at);int r;do{r=clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&target,nullptr);}while(r==EINTR);require(r==0,"clock_nanosleep failed");
#endif
 }
};
struct Shared { std::atomic<ns> expiry{0}; std::atomic<int> beats{0}; std::atomic<int> feed{0}, buffer{0}; std::atomic<int> ready[6]{}, ended[6]{}; char failure[9][512]{}; };
struct SharedRegion { Shared* ptr; SharedRegion(){void* m=mmap(nullptr,sizeof(Shared),PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANON,-1,0);require(m!=MAP_FAILED,"shared state allocation failed");ptr=new(m) Shared;require(ptr->expiry.is_lock_free()&&ptr->beats.is_lock_free(),"shared atomics must be lock-free");} ~SharedRegion(){ptr->~Shared();munmap(ptr,sizeof(Shared));} };
struct Record {int agent,job,slot,tick,pid,kind;ns actual;};
// Fixed-size records written atomically into a single observation-only pipe.
int kindCode(const std::string&k){if(k=="FEED_CLOSED")return 0;if(k=="BUFFER_ARMED")return 1;if(k=="CHAMBER_READY")return 2;if(k=="TRANSFER_START")return 3;if(k=="TRANSFER_END")return 4;return 5;}
const char* kindName(int k){const char* names[]={"FEED_CLOSED","BUFFER_ARMED","CHAMBER_READY","TRANSFER_START","TRANSFER_END","BUFFER_CAPTURE","COORDINATOR_KILLED"};return names[k];}
void emit(int fd,Record r){ssize_t n;do{n=write(fd,&r,sizeof(r));}while(n<0&&errno==EINTR);require(n==sizeof(r),"trace write failed");}
void closeFd(int fd){if(fd>=0)close(fd);}
void oneByte(int fd,char v){ssize_t n;do{n=write(fd,&v,1);}while(n<0&&errno==EINTR);require(n==1,"pipe write failed");}
bool readByte(int fd,char &v){ssize_t n;do{n=read(fd,&v,1);}while(n<0&&errno==EINTR);return n==1;}
void waitChild(pid_t p,int& status){pid_t r;do{r=waitpid(p,&status,0);}while(r<0&&errno==EINTR);require(r==p,"waitpid failed");}
struct Children {std::vector<pid_t> p;~Children(){for(auto id:p)if(id>0){kill(id,SIGKILL);int st;while(waitpid(id,&st,0)<0&&errno==EINTR){}}}void done(pid_t id){for(auto&x:p)if(x==id)x=0;}};
}
int run(const Scenario&s,const Plan&p,int tickMs,bool stress){
 auto policy=project(s,p);std::vector<int> agents;for(const auto&e:policy)agents.push_back(e.agent);
 std::sort(agents.begin(),agents.end());agents.erase(std::unique(agents.begin(),agents.end()),agents.end());
 // QNX priority isolation: keep CPU burners at inherited priority, give recovery
 // agents one additional priority level without changing policy or deadlines.
 int basePriority=0, recoveryPriority=0;
#ifdef __QNXNTO__
 int schedulingPolicy=0; struct sched_param scheduling{};
 require(pthread_getschedparam(pthread_self(),&schedulingPolicy,&scheduling)==0,"cannot read inherited scheduling parameters");
 basePriority=scheduling.sched_priority;recoveryPriority=basePriority;
 const char* equal=std::getenv("MOIRAI_EQUAL_PRIORITY");
 if(!(equal&&std::string(equal)=="1")){
  const int maximum=sched_get_priority_max(schedulingPolicy);
  require(maximum>=0&&basePriority<maximum&&basePriority<63,"no unprivileged priority headroom; use equal-priority diagnostic mode");
  recoveryPriority=basePriority+1;
 }
#endif
 const ns tick=ns(tickMs)*1000000;SharedRegion region;auto* shared=region.ptr;shared->expiry.store(now()+3000000000LL); // startup guard until renewable lease begins
 ns epoch=0;
 int trace[2],ack[2];require(pipe(trace)==0&&pipe(ack)==0,"pipe setup failed");
 std::vector<std::vector<int>> arms(agents.size(),std::vector<int>(2,-1));for(auto&v:arms)require(pipe(v.data())==0,"arm pipe failed");
 Children children;std::vector<pid_t> agentPids;
 for(size_t i=0;i<agents.size();i++){
  pid_t child=fork();require(child>=0,"fork agent failed");if(child==0){std::string context="startup";try{
#ifdef __QNXNTO__
   if(recoveryPriority!=basePriority){
    auto desired=scheduling;desired.sched_priority=recoveryPriority;
    int rc=pthread_setschedparam(pthread_self(),schedulingPolicy,&desired);
    require(rc==0,"recovery scheduling setup failed: "+std::to_string(rc));
    int actualPolicy=0;struct sched_param actualPriority{};
    require(pthread_getschedparam(pthread_self(),&actualPolicy,&actualPriority)==0&&actualPolicy==schedulingPolicy&&actualPriority.sched_priority==recoveryPriority,"recovery scheduling verification failed");
   }
#endif
   closeFd(trace[0]);closeFd(ack[0]);for(size_t j=0;j<arms.size();j++){closeFd(arms[j][1]);if(j!=i)closeFd(arms[j][0]);}
   Clock clock;char token=0;require(readByte(arms[i][0],token)&&token=='A',"agent not armed");closeFd(arms[i][0]);
   // Agents independently observe one atomic renewable lease; no coordinator RPC is needed after expiry.
   oneByte(ack[1],'R');closeFd(ack[1]);ns transferStart=0;
   for(;;){ns lease=shared->expiry.load();if(now()>=lease && shared->expiry.load()==lease){epoch=lease;break;}clock.wait(std::min(lease,now()+10000000));}
   auto await=[&](auto condition,ns limit,const char* dependency){while(!condition()){ns observed=now();if(observed>=limit)throw std::runtime_error(std::string("execution prerequisite timed out: ")+dependency+"; observed_ms="+std::to_string((observed-epoch)/1000000.0)+"; limit_ms="+std::to_string((limit-epoch)/1000000.0));clock.wait(std::min(limit,now()+1000000));}};
   for(auto&e:policy)if(e.agent==agents[i]){
    context=e.kind+(e.job>=0?" "+s.jobs[e.job].id:"");
    ns target=epoch+ns(e.tick)*tick;int k=kindCode(e.kind);
    if(k==4)target=std::max(target,transferStart+ns(duration(s,e.job))*tick);
    clock.wait(target);
    if(k==3)await([&]{return shared->feed.load()&&shared->buffer.load()&&shared->ready[e.job].load();},epoch+ns(s.jobs[e.job].deadline)*tick-ns(duration(s,e.job)+1)*tick,"feed/buffer/chamber readiness");
    if(k==5)await([&]{return shared->ended[e.job].load()!=0;},epoch+ns(s.jobs[e.job].deadline)*tick,"transfer completion");
    ns actual=now();if(k==3){require(actual+ns(duration(s,e.job)+1)*tick<=epoch+ns(s.jobs[e.job].deadline)*tick,"insufficient remaining transfer margin");transferStart=actual;}
    if(k==5)require(actual<=epoch+ns(s.jobs[e.job].deadline)*tick,"capture deadline exceeded");
    emit(trace[1],{e.agent,e.job,e.slot,e.tick,static_cast<int>(getpid()),k,actual});
    if(k==0) shared->feed.store(1);
    if(k==1) shared->buffer.store(1);
    if(k==2) shared->ready[e.job].store(1);
    if(k==4) shared->ended[e.job].store(1);
   }
   closeFd(trace[1]);_exit(0);
  }catch(const std::exception&e){std::snprintf(shared->failure[agents[i]],sizeof(shared->failure[agents[i]]),"agent %d %s: %s",agents[i],context.c_str(),e.what());std::cerr<<"agent: "<<shared->failure[agents[i]]<<'\n';_exit(3);}}
  children.p.push_back(child);agentPids.push_back(child);
 }
 pid_t coordinator=fork();require(coordinator>=0,"fork coordinator failed");if(coordinator==0){try{
  closeFd(trace[0]);closeFd(trace[1]);closeFd(ack[0]);closeFd(ack[1]);for(auto&v:arms){closeFd(v[0]);oneByte(v[1],'A');closeFd(v[1]);}Clock clock;for(;;){shared->expiry.store(now()+300000000);shared->beats.fetch_add(1);clock.wait(now()+40000000);}
 }catch(...){_exit(4);}}
 children.p.push_back(coordinator);for(auto&v:arms){closeFd(v[0]);closeFd(v[1]);}closeFd(ack[1]);
 for(size_t i=0;i<agents.size();i++){pollfd a{ack[0],POLLIN,0};int r;do{r=poll(&a,1,500);}while(r<0&&errno==EINTR);char v;require(r>0&&readByte(ack[0],v)&&v=='R',"arming barrier failed");}closeFd(ack[0]);{Clock clock;ns limit=now()+1000000000;while(shared->beats.load()<4){require(now()<limit,"heartbeat startup timeout");clock.wait(now()+5000000);}}
 require(kill(coordinator,SIGKILL)==0,"coordinator termination failed");int st;waitChild(coordinator,st);children.done(coordinator);epoch=shared->expiry.load();require(WIFSIGNALED(st)&&WTERMSIG(st)==SIGKILL,"coordinator did not terminate by SIGKILL");emit(trace[1],{-1,-1,-1,-1,static_cast<int>(coordinator),6,now()});
 std::vector<pid_t> stressPids;if(stress){for(int i=0;i<2;i++){pid_t child=fork();require(child>=0,"stress fork failed");if(child==0){closeFd(trace[0]);closeFd(trace[1]);volatile uint64_t x=1;for(;;){x=x*1664525+1013904223;}}children.p.push_back(child);stressPids.push_back(child);}}
 closeFd(trace[1]);std::vector<Record> records;Record rec{};size_t have=0;
 // A bounded trace (at most 27 records) cannot fill a normal POSIX pipe.
 for(;;){pollfd tfd{trace[0],POLLIN|POLLHUP,0};int pr;do{pr=poll(&tfd,1,2000+120*tickMs);}while(pr<0&&errno==EINTR);require(pr>0,"trace deadline exceeded");ssize_t n=read(trace[0],reinterpret_cast<char*>(&rec)+have,sizeof(rec)-have);if(n<0&&errno==EINTR)continue;require(n>=0,"trace read failed");if(n==0){require(have==0,"truncated trace");break;}have+=n;if(have==sizeof(rec)){records.push_back(rec);have=0;}}
 closeFd(trace[0]);bool ok=true;std::vector<std::string> errors;auto fail=[&](const std::string&e){ok=false;errors.push_back(e);};
 for(size_t i=0;i<agentPids.size();i++){auto id=agentPids[i];waitChild(id,st);children.done(id);if(!WIFEXITED(st)||WEXITSTATUS(st)!=0){fail("agent failed");if(shared->failure[agents[i]][0])fail(shared->failure[agents[i]]);else fail("agent "+std::to_string(agents[i])+" exit status "+std::to_string(st));}}
 for(auto id:stressPids){kill(id,SIGKILL);waitChild(id,st);children.done(id);}
 std::sort(records.begin(),records.end(),[](auto&a,auto&b){return a.actual<b.actual;});
 if(records.empty()||records[0].kind!=6||records[0].actual>=epoch)fail("coordinator not killed before lease expiry");
 if(records.size()!=policy.size()+1)fail("missing or extra events");
 std::vector<ns> prep(s.jobs.size(),-1),start(s.jobs.size(),-1),end(s.jobs.size(),-1),capture(s.jobs.size(),-1);ns feed=-1,buffer=-1;ns lastEnd=-1,maxLate=0;std::vector<bool> matched(policy.size());
 for(auto&r:records){if(r.kind==6)continue;bool found=false;for(size_t i=0;i<policy.size();i++){auto&e=policy[i];if(!matched[i]&&r.agent==e.agent&&r.job==e.job&&r.slot==e.slot&&r.tick==e.tick&&r.kind==kindCode(e.kind)){matched[i]=true;found=true;break;}}if(!found){fail("unexpected event");continue;}
  ns target=epoch+ns(r.tick)*tick;if(r.actual<target)fail("early event");maxLate=std::max(maxLate,r.actual-target);
  if(r.kind==0)feed=r.actual;else if(r.kind==1)buffer=r.actual;else if(r.kind==2)prep[r.job]=r.actual;else if(r.kind==3){start[r.job]=r.actual;if(lastEnd>r.actual)fail("robot overlap");}else if(r.kind==4){end[r.job]=r.actual;lastEnd=r.actual;}else if(r.kind==5)capture[r.job]=r.actual;
 }
 for(auto&t:p.transfers){int j=t.job;if(feed<0||buffer<0||prep[j]<0||start[j]<0||end[j]<0||capture[j]<0||start[j]<std::max({feed,buffer,prep[j]})||end[j]-start[j]<ns(duration(s,j))*tick||capture[j]<end[j]||capture[j]>epoch+ns(s.jobs[j].deadline)*tick)fail("actual physical-event ordering or deadline violation: "+s.jobs[j].id);}
 for(auto&r:records){std::cout<<"{\"type\":\"event\",\"platform\":"<<quote(platform())<<",\"event\":"<<quote(kindName(r.kind))<<",\"agent\":"<<quote(r.agent<0?"COORDINATOR":agentName(r.agent))<<",\"agent_id\":"<<r.agent<<",\"pid\":"<<r.pid<<",\"job\":"<<(r.job<0?"null":quote(s.jobs[r.job].id))<<",\"slot\":"<<r.slot<<",\"scheduled_tick\":"<<r.tick<<",\"actual_ms\":"<<(r.actual-epoch)/1000000.0<<",\"lateness_us\":"<<(r.kind==6?0:(r.actual-epoch-ns(r.tick)*tick)/1000)<<"}\n";}
 std::cout<<"{\"type\":\"summary\",\"platform\":"<<quote(platform())<<",\"valid\":"<<(ok?"true":"false")<<",\"coordinator_pid\":"<<coordinator<<",\"lease_mode\":\"renewable-shared\",\"heartbeats\":"<<shared->beats.load()<<",\"agents\":"<<agents.size()<<",\"max_lateness_us\":"<<maxLate/1000<<",\"tick_ms\":"<<tickMs<<",\"stress\":"<<(stress?"true":"false")<<",\"scheduling_mode\":"<<quote(basePriority==recoveryPriority?"inherited":"qnx-priority-isolation")<<",\"base_priority\":"<<basePriority<<",\"recovery_priority\":"<<recoveryPriority<<",\"errors\":[";for(size_t i=0;i<errors.size();i++){if(i)std::cout<<',';std::cout<<quote(errors[i]);}std::cout<<"]}\n";return ok?0:5;
}
}
