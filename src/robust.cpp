#include "model.hpp"
namespace moirai {
// Two-stage robust admission: common admitted set, profile-specific recourse.
// Profiles must be distinguished BEFORE activation; no clairvoyant mid-fault switching.
int robust(const std::vector<Scenario>& profiles){
 const auto&base=profiles.front();int n=static_cast<int>(base.jobs.size()),required=0;
 for(int i=0;i<n;i++)if(base.jobs[i].mandatory)required|=1<<i;
 for(auto&s:profiles){require(s.jobs.size()==base.jobs.size()&&s.slots==base.slots,"profile job/slot mismatch");for(int i=0;i<n;i++)require(s.jobs[i].id==base.jobs[i].id&&s.jobs[i].value==base.jobs[i].value&&s.jobs[i].mandatory==base.jobs[i].mandatory,"profile identity mismatch");}
 int best=-1,bestMask=0;std::vector<Plan> bestPlans;uint64_t examined=0;
 for(int mask=0;mask<(1<<n);mask++){
  if((mask&required)!=required)continue;
  int value=0;for(int i=0;i<n;i++)if(mask&(1<<i))value+=base.jobs[i].value;
  if(value<=best)continue;
  ++examined;bool ok=true;std::vector<Plan> plans;
  for(auto&s:profiles){Scenario sub{s.slots,s.available,s.delay,{}};std::vector<int> mapping;
   for(int i=0;i<n;i++)if(mask&(1<<i)){auto j=s.jobs[i];j.mandatory=1;sub.jobs.push_back(j);mapping.push_back(i);}
   auto p=solve(sub);if(!p.feasible){ok=false;break;}
   for(auto&t:p.transfers)t.job=mapping[t.job];
   require(verify(s,p).empty(),"internal profile verification failed");plans.push_back(p);
  }
  if(ok){best=value;bestMask=mask;bestPlans=plans;}
 }
 std::cout<<"{\"feasible\":"<<(best>=0?"true":"false")<<",\"value\":"<<std::max(0,best)<<",\"candidate_sets_examined\":"<<examined<<",\"admitted\":[";
 bool comma=false;for(int i=0;i<n;i++)if(bestMask&(1<<i)){if(comma)std::cout<<',';comma=true;std::cout<<quote(base.jobs[i].id);}std::cout<<"],\"profiles\":[";
 for(size_t i=0;i<bestPlans.size();i++){if(i)std::cout<<',';printPlan(profiles[i],bestPlans[i],std::cout);}std::cout<<"]}\n";return 0;
}
}
