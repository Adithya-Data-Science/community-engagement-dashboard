#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <queue>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
struct Stage { string resource; double cycles, bytes, hit; };
struct Job { string id, workload; double arrival; vector<Stage> stages; };
struct Event { double t; size_t job, stage; bool operator>(const Event& e) const { return t!=e.t?t>e.t:job>e.job; } };
struct Resource { double rate, free=0, busy=0; };
vector<string> split(string s,char sep){vector<string> v; string x; istringstream ss(s); while(getline(ss,x,sep))v.push_back(x);return v;}
int main(int argc,char** argv){
try {
 if(argc!=5)throw runtime_error("usage: soc trace.csv bus_MBps dram_MBps compute_multiplier");
 double bus=stod(argv[2]),dram=stod(argv[3]),scale=stod(argv[4]); if(!isfinite(bus)||!isfinite(dram)||!isfinite(scale)||bus<=0||dram<=0||scale<=0)throw runtime_error("rates must be positive and finite");
 map<string,Resource> r={{"CPU",{1800*scale}},{"GPU",{4500*scale}},{"NPU",{10000*scale}},{"ISP",{2800*scale}},{"BUS",{bus}},{"DRAM",{dram}}};
 ifstream f(argv[1]); if(!f)throw runtime_error("trace missing");
 string line; getline(f,line); if(line!="job,workload,arrival_us,resource,cycles,bytes,cache_hit")throw runtime_error("invalid header");
 vector<Job> jobs; map<string,size_t> index;
 while(getline(f,line)){if(line.empty())continue; auto v=split(line,',');if(v.size()!=7)throw runtime_error("bad trace row");
  double arrival=stod(v[2]),cycles=stod(v[4]),bytes=stod(v[5]),hit=stod(v[6]);
  if(!isfinite(arrival)||!isfinite(cycles)||!isfinite(bytes)||!isfinite(hit)||arrival<0||cycles<0||bytes<0||hit<0||hit>1||!r.count(v[3])||v[3]=="BUS"||v[3]=="DRAM")throw runtime_error("bad trace values");
  if(!index.count(v[0])){ index[v[0]]=jobs.size();jobs.push_back({v[0],v[1],arrival,{}});}
  auto& j=jobs[index[v[0]]];if(j.arrival!=arrival||j.workload!=v[1])throw runtime_error("inconsistent job");
  // Each stage issues off-chip misses through interconnect and DRAM, then executes.
  // Represent two cache-hit levels as effective aggregate miss fraction, not actual cache simulation.
  if(bytes*(1-hit)>0){j.stages.push_back({"BUS",0,bytes*(1-hit),0});j.stages.push_back({"DRAM",0,bytes*(1-hit),0});}
  j.stages.push_back({v[3],cycles,0,0});
 }
 if(jobs.empty())throw runtime_error("empty trace");
 priority_queue<Event,vector<Event>,greater<Event>> q;
 vector<double> end(jobs.size()),wait(jobs.size());
 for(size_t i=0;i<jobs.size();i++)q.push({jobs[i].arrival,i,0});
 while(!q.empty()){auto e=q.top();q.pop();auto& j=jobs[e.job];auto& st=j.stages[e.stage];auto& rr=r.at(st.resource);
  double duration=(st.cycles+st.bytes)/rr.rate;double start=max(e.t,rr.free);wait[e.job]+=start-e.t;
  rr.free=start+duration;rr.busy+=duration;
  if(e.stage+1<j.stages.size())q.push({rr.free,e.job,e.stage+1});else end[e.job]=rr.free;
 }
 double horizon=*max_element(end.begin(),end.end());cout<<fixed<<setprecision(6);
 cout<<"job,workload,arrival_us,finish_us,latency_us,queue_us\n";
 for(size_t i=0;i<jobs.size();i++)cout<<jobs[i].id<<","<<jobs[i].workload<<","<<jobs[i].arrival<<","<<end[i]<<","<<end[i]-jobs[i].arrival<<","<<wait[i]<<"\n";
 for(auto& [name,rr]:r)cerr<<name<<","<<(horizon?rr.busy/horizon:0)<< "\n";
 return 0;
} catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
}
