#include "model.hpp"
#include <random>
namespace moirai {
namespace {
// Fixed-order greedy baseline; prioritises mandatory jobs, then earliest deadline.
Plan greedy(const Scenario&s){Plan p;p.feasible=true;std::vector<int> order;for(int i=0;i<(int)s.jobs.size();i++)order.push_back(i);std::sort(order.begin(),order.end(),[&](int a,int b){auto&x=s.jobs[a];auto&y=s.jobs[b];if(x.mandatory!=y.mandatory)return x.mandatory>y.mandatory;return x.deadline<y.deadline;});int freeAt=1,used=0;
 for(int i:order){auto&j=s.jobs[i];int mask=j.mask&s.available&~used, start=std::max(freeAt,j.ready+1),end=start+duration(s,i);if(!mask||end+2>j.deadline){if(j.mandatory){p.feasible=false;return p;}continue;}int slot=0;while(!(mask&(1<<slot)))slot++;used|=1<<slot;freeAt=end+1;p.value+=j.value;p.transfers.push_back({i,slot,start,end});}return p;}
}
int benchmark(int count,uint32_t seed){require(count>=1&&count<=100000,"count outside range");std::mt19937 rng(seed);int exact=0,baseline=0,better=0,invalid=0;long long ev=0,bv=0;std::vector<double> us;uint64_t nodes=0;
 for(int c=0;c<count;c++){Scenario s{3,7,int(rng()%3),{}};if(c%7==0)s.available=3;int n=2+rng()%4;for(int i=0;i<n;i++){int ready=rng()%5; s.jobs.push_back({"W"+std::to_string(i),ready,ready+4+int(rng()%14),1+int(rng()%5),1+int(rng()%7),10+int(rng()%91),i==0?1:0});}
  auto t=std::chrono::steady_clock::now();auto p=solve(s);us.push_back(std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t).count());auto g=greedy(s);nodes+=p.nodes;bool pv=p.feasible&&verify(s,p).empty(),gv=g.feasible&&verify(s,g).empty();if(p.feasible&&!pv)invalid++;if(gv&&(!pv||g.value>p.value))invalid++;exact+=pv;baseline+=gv;ev+=pv?p.value:0;bv+=gv?g.value:0;better+=(pv?p.value:0)>(gv?g.value:0);
 }
 std::sort(us.begin(),us.end());auto pct=[&](double p){return us[static_cast<size_t>((us.size()-1)*p)];};std::cout<<"{\"cases\":"<<count<<",\"seed\":"<<seed<<",\"exact_feasible\":"<<exact<<",\"greedy_feasible\":"<<baseline<<",\"exact_utility\":"<<ev<<",\"greedy_utility\":"<<bv<<",\"exact_better_cases\":"<<better<<",\"invariant_failures\":"<<invalid<<",\"search_nodes\":"<<nodes<<",\"p50_us\":"<<pct(.5)<<",\"p95_us\":"<<pct(.95)<<",\"p99_us\":"<<pct(.99)<<",\"max_us\":"<<us.back()<<"}\n";return invalid?5:0;
}
}
