#include "model.hpp"
using namespace moirai;
int main(int argc,char**argv){try{
 require(argc>=2,"usage: moirai plan SCENARIO [PLAN] | verify SCENARIO PLAN | run SCENARIO PLAN [tick_ms] [stress] | benchmark [count] [seed]");std::string cmd=argv[1];
 if(cmd=="robust"){require(argc>=4&&argc<=10,"robust requires 2..8 profile files");std::vector<Scenario> profiles;for(int i=2;i<argc;i++)profiles.push_back(loadScenario(argv[i]));return robust(profiles);}
 if(cmd=="benchmark")return benchmark(argc>2?std::stoi(argv[2]):1000,argc>3?static_cast<uint32_t>(std::stoul(argv[3])):42);
 require(argc>=3,"scenario path missing");auto s=loadScenario(argv[2]);
 if(cmd=="atlas"){
  int base=s.jobs[0].deadline;std::cout<<"{\"deadline_base\":"<<base<<",\"cells\":[";bool first=true;
  for(int d=0;d<=6;d++){for(int delta=-3;delta<=5;delta++){Scenario t=s;t.delay=std::min(20,s.delay+d);t.jobs[0].deadline=std::max(1,std::min(120,base+delta));auto a=solve(t);if(!first)std::cout<<',';first=false;std::cout<<"{\"delay\":"<<t.delay<<",\"deadline\":"<<t.jobs[0].deadline<<",\"feasible\":"<<(a.feasible?"true":"false")<<",\"verified\":"<<(a.feasible&&verify(t,a).empty()?"true":"false")<<",\"value\":"<<a.value<<",\"admitted\":"<<a.transfers.size()<<'}';}}
  std::cout<<"]}\n";return 0;
 }
 if(cmd=="plan"){auto p=solve(s);if(argc>3)savePlan(p,argv[3]);printPlan(s,p,std::cout);return 0;}
 require(argc>=4,"plan path missing");auto p=loadPlan(argv[3]);auto error=verify(s,p);
 if(cmd=="verify"){std::cout<<"{\"valid\":"<<(error.empty()?"true":"false")<<",\"reason\":"<<quote(error.empty()?"model constraints satisfied":error)<<"}\n";return error.empty()?0:2;}
 if(cmd=="run"){require(error.empty(),"refusing invalid policy: "+error);int tick=argc>4?std::stoi(argv[4]):80;require(tick>=20&&tick<=1000,"tick must be 20..1000 ms");return run(s,p,tick,argc>5&&std::string(argv[5])=="stress");}
 throw std::runtime_error("unknown command");
 }catch(const std::exception&e){std::cerr<<"MOIRAI: "<<e.what()<<'\n';return 1;}}
