// Exact GMP arithmetic. Generates compressed upper table and exact one-zero lower scan.
#include <gmpxx.h>
#include <vector>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <cassert>
#include <string>
#include <thread>
using U=__uint128_t;
constexpr unsigned m=24,M=1u<<m,d=M/4,c=16,k=d+c+1,n=k-1,a=37,W=1u<<19,L0=k-W;
template<class T> void write(std::ofstream& f,T x){f.write((char*)&x,sizeof x);}
U packed(const mpz_class& x){uint64_t words[2]={0,0};size_t count=0;assert(mpz_sizeinbase(x.get_mpz_t(),2)<=128);mpz_export(words,&count,-1,8,0,0,x.get_mpz_t());return (U(words[1])<<64)|words[0];}
void write128(std::ofstream& f,const mpz_class& x){U v=packed(x);write(f,uint64_t(v));write(f,uint64_t(v>>64));}
U ceil_shift(U x,unsigned g){return (x+((U(1)<<g)-1))>>g;}
mpz_class mod2(const mpz_class& x,unsigned bits){mpz_class r;mpz_fdiv_r_2exp(r.get_mpz_t(),x.get_mpz_t(),bits);return r;}
mpz_class constant(unsigned B,unsigned N,unsigned bits){mpz_class P,K=mpz_class(1)<<(bits-N),inv,three=3;
 mpz_powm_ui(P.get_mpz_t(),three.get_mpz_t(),B,K.get_mpz_t()); assert(mpz_invert(inv.get_mpz_t(),P.get_mpz_t(),K.get_mpz_t()));return (K-inv)* (mpz_class(1)<<N)+1;}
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
 // Parallel independent table blocks: start j by exact modular exponentiation.
 base();unsigned end=k-a+c;
 std::vector<unsigned> slopes;for(unsigned s=0;s<c;s++)slopes.push_back(s);for(unsigned s=end+1;s<d;s++)slopes.push_back(s);
 std::ofstream f("m24_table.bin",std::ios::binary);for(unsigned x:{m,k,c,a,end,(unsigned)slopes.size(),W,L0})write(f,x);
 for(unsigned s:slopes){unsigned B=s<c?s+d:s;for(unsigned x:{s,B,pm(B)})write(f,x);write128(f,constant(B,k,k+m)>>(k-64));}
 std::vector<U>A(W);std::vector<std::thread> threads;
 for(unsigned w=0;w<8;w++)threads.emplace_back([&,w]{
   unsigned begin=L0+uint64_t(W)*w/8,stop=L0+uint64_t(W)*(w+1)/8;
   mpz_class K=mpz_class(1)<<(k+m-begin),Y,inv,three=3,trunc;
   assert(mpz_invert(inv.get_mpz_t(),three.get_mpz_t(),K.get_mpz_t()));
   mpz_powm_ui(Y.get_mpz_t(),inv.get_mpz_t(),begin,K.get_mpz_t());
   for(unsigned j=begin;j<stop;j++){
     int shift=int(k-64)-int(j);
     if(shift>=0)trunc=Y>>shift;else trunc=Y<<(-shift);
     A[j-L0]=packed(trunc);
     K>>=1;Y=mod2(Y,k+m-j-1);
     unsigned u=mpz_fdiv_ui(Y.get_mpz_t(),3),invK=((k+m-j-1)%2?2:1);
     unsigned h=(3-(u*invK)%3)%3;if(h)Y+=K*h;
     mpz_divexact_ui(Y.get_mpz_t(),Y.get_mpz_t(),3);
   }
 });
 for(auto& t:threads)t.join();
 for(U x:A){write(f,uint64_t(x));write(f,uint64_t(x>>64));}
 // Lower at n=d+c follows by counting only, independently of the upper window.
 unsigned P=1;for(unsigned j=0;j<c-1;j++)P*=3;
 unsigned lowmissing=P<=M?M-2*(P/3):(M-1)/3+M/3-P/3+1;
 assert(lowmissing>n);
 std::cout<<"lower k="<<n<<" low_missing="<<lowmissing<<" possible_one_zero_words="<<n<<" counting_deficit="<<lowmissing-n<<std::endl;
 std::cout<<"terminal search window starts "<<L0<<" length "<<W<<std::endl;
 std::cout<<"transfer covers b="<<c<<".."<<end<<" ("<<end-c+1<<" classes); "<<slopes.size()<<" exceptions"<<std::endl;
}
