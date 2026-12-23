// Full-precision endpoint identity and batched direct modular trajectories for a subset.
#include <gmpxx.h>
#include <vector>
#include <map>
#include <set>
#include <fstream>
#include <sstream>
#include <iostream>
#include <cassert>
#include <cstdint>
#include <thread>
#include <array>
constexpr unsigned m=23,M=1u<<m,d=M/4,c=16,k=d+c+1,a=37,end=k-a+c;
mpz_class mod2(const mpz_class& x,unsigned bits){mpz_class r;mpz_fdiv_r_2exp(r.get_mpz_t(),x.get_mpz_t(),bits);return r;}
struct Sample{unsigned s,t;std::vector<unsigned> zs;};
int main(){
 std::vector<Sample> samples;std::set<unsigned> need;
 for(unsigned s=0;s<d;s++)if(s<c||s>end){
   std::ifstream f("m23_sample_"+std::to_string(s)+".txt");assert(f);
   std::string line;unsigned i=0,B=s<c?s+d:s;
   while(std::getline(f,line)){
     // First eight and every 128th retained sample thereafter (sample file contains first 32 and every 4096th witness).
     bool take=i<8||(i>=32&&(i-32)%128==0);i++;if(!take)continue;
     std::stringstream ss(line);Sample v;v.s=s;ss>>v.t;unsigned j;while(ss>>j)v.zs.push_back(j),need.insert(j);assert(v.zs.size()==k-B);samples.push_back(v);
   }
 }
 std::map<unsigned,mpz_class>A;mpz_class K=mpz_class(1)<<(k+m);
 std::array<std::map<unsigned,mpz_class>,8> blocks;std::vector<std::thread> workers;
 for(unsigned w=0;w<8;w++)workers.emplace_back([&,w]{
   unsigned begin=uint64_t(k)*w/8,stop=uint64_t(k)*(w+1)/8;
   mpz_class mod=mpz_class(1)<<(k+m-begin),Y,inv,three=3;
   assert(mpz_invert(inv.get_mpz_t(),three.get_mpz_t(),mod.get_mpz_t()));mpz_powm_ui(Y.get_mpz_t(),inv.get_mpz_t(),begin,mod.get_mpz_t());
   auto it=need.lower_bound(begin);
   for(unsigned j=begin;j<stop&&it!=need.end()&&*it<stop;j++){
     if(*it==j){blocks[w].emplace(j,Y<<j);++it;}
     mod>>=1;Y=mod2(Y,k+m-j-1);
     unsigned u=mpz_fdiv_ui(Y.get_mpz_t(),3),invK=((k+m-j-1)%2?2:1);
     unsigned h=(3-(u*invK)%3)%3;if(h)Y+=mod*h;mpz_divexact_ui(Y.get_mpz_t(),Y.get_mpz_t(),3);
   }
 });
 for(auto& t:workers)t.join();for(auto& b:blocks)A.merge(b);assert(A.size()==need.size());
 std::map<unsigned,mpz_class>constants;
 std::map<unsigned,unsigned> pms;
 for(auto& v:samples){
   unsigned B=v.s<c?v.s+d:v.s;
   if(!constants.count(B)){mpz_class P,inv;mpz_ui_pow_ui(P.get_mpz_t(),3,B);assert(mpz_invert(inv.get_mpz_t(),P.get_mpz_t(),K.get_mpz_t()));constants[B]=mod2(1-(inv<<k),k+m);pms[B]=mpz_fdiv_ui(P.get_mpz_t(),M);}
   mpz_class Q=constants[B];uint64_t w=1;for(auto j:v.zs){Q+=w*A.at(j);w*=3;}Q=mod2(Q,k+m);
   mpz_class r=mod2(-Q,k),ceil=(Q+r)>>k;
   assert((uint64_t(pms[B])*ceil.get_ui())%M==v.t);
   mpz_class x=r;unsigned start=0,b=0;
   auto zs=v.zs;zs.push_back(k);
   for(unsigned j:zs){unsigned L=j-start;mpz_class xp=x+1,P;assert(mpz_divisible_2exp_p(xp.get_mpz_t(),L));xp>>=L;mpz_ui_pow_ui(P.get_mpz_t(),3,L);
     x=mod2(P*xp-1,k-j+m);b+=L;if(j<k){assert(mpz_even_p(x.get_mpz_t()));x>>=1;}start=j+1;}
   assert(b==B&&mpz_fdiv_ui(x.get_mpz_t(),M)==v.t);
 }
 std::cout<<"exact full precision and direct modular subset checks: "<<samples.size()<<" PASS"<<std::endl;
}
