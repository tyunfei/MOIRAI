#include "model.hpp"
namespace moirai {
// Independent feasibility checker; does not call search or trust claimed score.
// Rejected/infeasible plans are not proof of infeasibility.
std::string verify(const Scenario&s,const Plan&p){
 if(!p.feasible)return "no feasible certificate";
 std::vector<int> seen(s.jobs.size(),0), occupied(s.slots,0);int value=0;
 for(auto&t:p.transfers){
  if(t.job<0||t.job>=(int)s.jobs.size()||t.slot<0||t.slot>=s.slots)return "index out of bounds";
  if(seen[t.job]++)return "duplicate obligation";
  if(occupied[t.slot]++)return "buffer reused";
  const auto&j=s.jobs[t.job];
  if(!((1<<t.slot)&j.mask&s.available))return "incompatible or unavailable buffer";
  if(t.start<j.ready+1||t.start>120||t.end<0||t.end>120||t.end-t.start!=j.duration+s.delay||t.end+2>j.deadline)return "release, duration or deadline violation";
  value+=j.value;
 }
 for(size_t i=0;i<s.jobs.size();i++)if(s.jobs[i].mandatory&&!seen[i])return "mandatory obligation omitted";
 for(size_t i=0;i<p.transfers.size();i++)for(size_t j=i+1;j<p.transfers.size();j++){
  auto&a=p.transfers[i];auto&b=p.transfers[j];if(!(a.end+1<=b.start||b.end+1<=a.start))return "shared robot overlap or missing guard";
 }
 if(value!=p.value)return "incorrect utility";
 return "";
}
}
