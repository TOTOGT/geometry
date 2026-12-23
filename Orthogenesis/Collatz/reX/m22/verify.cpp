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
constexpr unsigned m=22,M=1u<<m,d=M/4,c=15,k=d+c+1,a=35,end=k-a+c;
mpz_class mod2(const mpz_class& x,unsigned bits){mpz_class r;mpz_fdiv_r_2exp(r.get_mpz_t(),x.get_mpz_t(),bits);return r;}
struct Sample{unsigned s,t;std::vector<unsigned> zs;};
int main(){
 std::vector<Sample> samples;std::set<unsigned> need;
 for(unsigned s=0;s<d;s++)if(s<c||s>end){
   std::ifstream f("m22_sample_"+std::to_string(s)+".txt");assert(f);
   std::string line;unsigned i=0,B=s<c?s+d:s;
   while(std::getline(f,line)){
     // First eight and every 32nd retained sample thereafter (sample file contains first 32 and every 4096th witness).
     bool take=i<8||(i>=32&&(i-32)%32==0);i++;if(!take)continue;
     std::stringstream ss(line);Sample v;v.s=s;ss>>v.t;unsigned j;while(ss>>j)v.zs.push_back(j),need.insert(j);assert(v.zs.size()==k-B);samples.push_back(v);
   }
 }
 std::map<unsigned,mpz_class>A;mpz_class K=mpz_class(1)<<(k+m),mod=K,Y=1;
 for(unsigned j=0;j<k;j++){
   if(need.count(j))A.emplace(j,Y<<j);
   mod>>=1;Y=mod2(Y,k+m-j-1);
   unsigned u=mpz_fdiv_ui(Y.get_mpz_t(),3),invK=mpz_fdiv_ui(mod.get_mpz_t(),3);
   unsigned h=(3-(u*invK)%3)%3;if(h)Y+=mod*h;mpz_divexact_ui(Y.get_mpz_t(),Y.get_mpz_t(),3);
 }
 std::map<unsigned,mpz_class>constants;
 std::map<unsigned,unsigned> pms;
 for(auto& v:samples){
   unsigned B=v.s<c?v.s+d:v.s;
   if(!constants.count(B)){mpz_class P,inv;mpz_ui_pow_ui(P.get_mpz_t(),3,B);assert(mpz_invert(inv.get_mpz_t(),P.get_mpz_t(),K.get_mpz_t()));constants[B]=mod2(1-(inv<<k),k+m);pms[B]=mpz_fdiv_ui(P.get_mpz_t(),M);}
   mpz_class Q=constants[B];unsigned w=1;for(auto j:v.zs){Q+=w*A.at(j);w*=3;}Q=mod2(Q,k+m);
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
