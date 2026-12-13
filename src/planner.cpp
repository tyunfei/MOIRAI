#include "model.hpp"
namespace moirai {
// Exact finite search. For a fixed transfer order, earliest feasible start is
// dominant: it never reduces future options. Slots are held until recovery ends.
// Separate guard ticks leave time for chamber readiness and buffer capture.
namespace {
struct Search {
 const Scenario&s; Plan best; int required=0; std::vector<Transfer> stack; uint64_t nodes=0;
 explicit Search(const Scenario& input):s(input){for(size_t i=0;i<s.jobs.size();i++)if(s.jobs[i].mandatory)required|=1<<i;}
 void dfs(int used,int occupied,int robotFree,int value){
  ++nodes;
  if((used&required)==required && (!best.feasible||value>best.value||(value==best.value&&stack.size()>best.transfers.size()))){best.feasible=true;best.value=value;best.transfers=stack;}
  int upper=value;for(size_t i=0;i<s.jobs.size();i++)if(!(used&(1<<i)))upper+=s.jobs[i].value;
  if(best.feasible&&upper<best.value)return;
  for(int i=0;i<(int)s.jobs.size();i++){
   if(used&(1<<i))continue;
   const auto&j=s.jobs[i]; int start=std::max(robotFree,j.ready+1), end=start+duration(s,i);
   if(end+2>j.deadline)continue;
   int free=j.mask&s.available&~occupied;
   for(int slot=0;slot<s.slots;slot++)if(free&(1<<slot)){
    stack.push_back({i,slot,start,end});dfs(used|(1<<i),occupied|(1<<slot),end+1,value+j.value);stack.pop_back();
   }
  }
 }
};
}
Plan solve(const Scenario&s){Search search(s);search.dfs(0,0,1,0);search.best.nodes=search.nodes;return search.best;}
void printPlan(const Scenario&s,const Plan&p,std::ostream& o){
 o<<"{\"feasible\":"<<(p.feasible?"true":"false")<<",\"value\":"<<p.value<<",\"nodes\":"<<p.nodes<<",\"verified\":"<<(verify(s,p).empty()?"true":"false")<<",\"admitted\":[";
 bool first=true;int used=0;for(auto&t:p.transfers){if(!first)o<<',';first=false;used|=1<<t.job;o<<quote(s.jobs[t.job].id);}o<<"],\"deferred\":[";first=true;
 for(int i=0;i<(int)s.jobs.size();i++)if(!(used&(1<<i))){if(!first)o<<',';first=false;o<<quote(s.jobs[i].id);}
 o<<"],\"transfers\":[";first=true;
 for(auto&t:p.transfers){if(!first)o<<',';first=false;o<<"{\"job\":"<<quote(s.jobs[t.job].id)<<",\"index\":"<<t.job<<",\"slot\":"<<t.slot<<",\"start\":"<<t.start<<",\"end\":"<<t.end<<",\"deadline\":"<<s.jobs[t.job].deadline<<",\"slack\":"<<s.jobs[t.job].deadline-t.end-1<<'}';}
 o<<"],\"events\":[";first=true;if(p.feasible)for(auto&e:project(s,p)){if(!first)o<<',';first=false;o<<"{\"tick\":"<<e.tick<<",\"agent\":"<<quote(agentName(e.agent))<<",\"agent_id\":"<<e.agent<<",\"job\":"<<(e.job<0?"null":quote(s.jobs[e.job].id))<<",\"slot\":"<<e.slot<<",\"event\":"<<quote(e.kind)<<'}';}o<<"]}\n";
}
}
