// Exact GMP arithmetic. Generates compressed upper table and exact one-zero lower scan.
#include <gmpxx.h>
#include <vector>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <cassert>
#include <string>
using U=__uint128_t;
constexpr unsigned m=21,M=1u<<m,d=M/4,c=14,k=d+c+1,n=k-1,a=33;
template<class T> void write(std::ofstream& f,T x){f.write((char*)&x,sizeof x);}
void write128(std::ofstream& f,const mpz_class& x){uint64_t words[2]={0,0};size_t count=0;mpz_export(words,&count,-1,8,0,0,x.get_mpz_t());assert(count<=2);write(f,words[0]);write(f,words[1]);}
mpz_class mod2(const mpz_class& x,unsigned bits){mpz_class r;mpz_fdiv_r_2exp(r.get_mpz_t(),x.get_mpz_t(),bits);return r;}
mpz_class constant(unsigned B,unsigned N,unsigned bits){mpz_class P,K=mpz_class(1)<<bits,inv;
 mpz_ui_pow_ui(P.get_mpz_t(),3,B); assert(mpz_invert(inv.get_mpz_t(),P.get_mpz_t(),K.get_mpz_t()));return mod2(1-(inv<<N),bits);}
unsigned pm(unsigned B){unsigned p=1;for(unsigned i=0;i<B;i++)p=(p*3)%M;return p;}
void base(){
 std::vector<unsigned>P(c+1,1);for(unsigned b=1;b<=c;b++)P[b]=3*P[b-1];
 std::vector<std::vector<uint8_t>> E(c+1),F(c+1);
 for(unsigned b=0;b<=c;b++)E[b].resize(P[b]),F[b].resize(P[b]);
 E[0][0]=1;
 for(unsigned depth=0;depth<a;depth++){
   for(unsigned b=0;b<=c;b++)std::fill(F[b].begin(),F[b].end(),0);
   for(unsigned b=0;b<=c;b++)for(unsigned t=0;t<P[b];t++)if(E[b][t]){
     F[b][(t+P[b]*(t%2))/2]=1;
     if(b<c)F[b+1][(3*(t+P[b]*(1-t%2))+1)/2]=1;
   }
   E.swap(F);
 }
 for(unsigned b=0;b<=c;b++){unsigned cnt=0;for(unsigned t=0;t<P[b];t++){assert(bool(E[b][t])==(b==0?t==0:t%3!=0));cnt+=E[b][t];}if(b==c)std::cout<<"base E["<<a<<","<<c<<"]=V"<<c<<" count "<<cnt<<std::endl;}
 assert(P[c]>=2*M);
}
int main(){
 // Verify exact lower one-zero values while constructing high precision terms.
 base();unsigned end=k-a+c;
 std::vector<unsigned> slopes;for(unsigned s=0;s<c;s++)slopes.push_back(s);for(unsigned s=end+1;s<d;s++)slopes.push_back(s);
 std::ofstream f("m21_table.bin",std::ios::binary);for(unsigned x:{m,k,c,a,end,(unsigned)slopes.size()})write(f,x);
 for(unsigned s:slopes){unsigned B=s<c?s+d:s;for(unsigned x:{s,B,pm(B)})write(f,x);write128(f,constant(B,k,k+m)>>(k-64));}
 std::vector<uint8_t> missing(M,1),got(M,0);unsigned P=1;for(unsigned j=0;j<c-1;j++)P*=3;
 for(unsigned t=1;t<P;t++)if(t%3)missing[t%M]=0;
 unsigned lowmissing=std::count(missing.begin(),missing.end(),1);
 mpz_class C=constant(n-1,n,n+m),K=mpz_class(1)<<(k+m),X=1,Q;unsigned PM=pm(n-1);unsigned invK=mpz_fdiv_ui(K.get_mpz_t(),3);
 for(unsigned j=0;j<k;j++){
   write128(f,X>>(k-64));
   if(j<n){Q=mod2(C+X,n+m);Q+=(mpz_class(1)<<n)-1;Q>>=n;unsigned t=(uint64_t(PM)*Q.get_ui())%M;got[t]=1;}
   X=mod2(X*2,k+m);unsigned u=mpz_fdiv_ui(X.get_mpz_t(),3);unsigned h=(3-(u*invK)%3)%3;if(h)X+=K*h;assert(mpz_divisible_ui_p(X.get_mpz_t(),3));mpz_divexact_ui(X.get_mpz_t(),X.get_mpz_t(),3);
 }
 unsigned remain=0,first=M;for(unsigned t=0;t<M;t++)if(missing[t]&&!got[t]){remain++;first=std::min(first,t);}
 std::cout<<"lower k="<<n<<" low_missing="<<lowmissing<<" one_zero_distinct="<<std::count(got.begin(),got.end(),1)<<" union_missing="<<remain<<" first_missing="<<first<<std::endl;
 assert(remain>0);
 std::cout<<"transfer covers b="<<c<<".."<<end<<" ("<<end-c+1<<" classes); "<<slopes.size()<<" exceptions"<<std::endl;
}
