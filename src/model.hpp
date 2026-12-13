#pragma once
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
namespace moirai {
struct Job { std::string id; int ready, deadline, duration, mask, value, mandatory; };
struct Scenario { int slots, available, delay; std::vector<Job> jobs; };
struct Transfer { int job, slot, start, end; };
struct Plan { bool feasible=false; int value=0; std::vector<Transfer> transfers; uint64_t nodes=0; };
struct Event { int tick, agent, job, slot; std::string kind; };
inline void require(bool ok,const std::string& s){if(!ok) throw std::runtime_error(s);}
inline Scenario readScenario(std::istream& in){
 Scenario s{}; std::string tag; int n=0; require(bool(in>>tag>>s.slots>>s.available>>s.delay>>n)&&tag=="MOIRAI1","invalid scenario header");
 require(s.slots>=1&&s.slots<=6&&s.available>=0&&s.available<(1<<s.slots)&&s.delay>=0&&s.delay<=20&&n>=1&&n<=6,"scenario outside supported bounds");
 for(int i=0;i<n;i++){Job j{};require(bool(in>>j.id>>j.ready>>j.deadline>>j.duration>>j.mask>>j.value>>j.mandatory),"invalid job");
 require(!j.id.empty()&&j.id.size()<=24&&j.id.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")==std::string::npos,"invalid job id");
 require(j.ready>=0&&j.ready<=100&&j.deadline>=1&&j.deadline<=120&&j.duration>=1&&j.duration<=30&&j.mask>=1&&j.mask<(1<<s.slots)&&j.value>=1&&j.value<=10000&&(j.mandatory==0||j.mandatory==1),"invalid job constraints");
 for(const auto& old:s.jobs){require(old.id!=j.id,"duplicate job id");}
 s.jobs.push_back(j);}
 require(!(in>>tag),"trailing scenario tokens");return s;
}
inline Scenario loadScenario(const std::string& path){std::ifstream f(path);require(bool(f),"cannot open scenario: "+path);return readScenario(f);}
inline int duration(const Scenario&s,int j){return s.jobs.at(j).duration+s.delay;}
inline Plan readPlan(std::istream& in){Plan p;std::string tag;int f,n;require(bool(in>>tag>>f>>p.value>>n)&&tag=="PLAN1"&&(f==0||f==1)&&n>=0&&n<=6,"invalid plan header");p.feasible=f;for(int i=0;i<n;i++){Transfer t{};require(bool(in>>t.job>>t.slot>>t.start>>t.end),"invalid transfer");p.transfers.push_back(t);}require(!(in>>tag),"trailing plan tokens");return p;}
inline Plan loadPlan(const std::string& path){std::ifstream f(path);require(bool(f),"cannot open plan: "+path);return readPlan(f);}
inline void savePlan(const Plan&p,const std::string& path){std::ofstream f(path);require(bool(f),"cannot write plan");f<<"PLAN1 "<<p.feasible<<' '<<p.value<<' '<<p.transfers.size()<<'\n';for(auto&t:p.transfers)f<<t.job<<' '<<t.slot<<' '<<t.start<<' '<<t.end<<'\n';require(bool(f),"plan write failed");}
inline std::string quote(const std::string&s){std::string o="\"";for(char c:s){if(c=='"'||c=='\\')o+='\\';if(c=='\n')o+="\\n";else if(c=='\r')o+="\\r";else if(c=='\t')o+="\\t";else if(static_cast<unsigned char>(c)>=32)o+=c;}return o+'"';}
inline std::vector<Event> project(const Scenario&s,const Plan&p){(void)s;std::vector<Event> e{{0,0,-1,-1,"FEED_CLOSED"},{0,1,-1,-1,"BUFFER_ARMED"}};for(auto&t:p.transfers){e.push_back({t.start-1,2+t.job,t.job,t.slot,"CHAMBER_READY"});e.push_back({t.start,8,t.job,t.slot,"TRANSFER_START"});e.push_back({t.end,8,t.job,t.slot,"TRANSFER_END"});e.push_back({t.end+1,1,t.job,t.slot,"BUFFER_CAPTURE"});}std::sort(e.begin(),e.end(),[](auto&a,auto&b){if(a.tick!=b.tick)return a.tick<b.tick;return a.agent<b.agent;});return e;}
inline const char* agentName(int a){return a==0?"FEEDER":a==1?"BUFFER":a==8?"TRANSFER":"CHAMBER";}
Plan solve(const Scenario&s);
std::string verify(const Scenario&s,const Plan&p);
void printPlan(const Scenario&s,const Plan&p,std::ostream& out);
int run(const Scenario&s,const Plan&p,int tickMs,bool stress=false);
int benchmark(int count,uint32_t seed);
int robust(const std::vector<Scenario>& profiles);
}
