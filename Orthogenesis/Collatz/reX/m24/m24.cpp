// Exact integer interval certificate. C++17 + OpenSSL SHA256.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <mutex>
#include <thread>
#include <vector>
#include <openssl/sha.h>
using U=__uint128_t;
struct Job{uint32_t s,B,pm;U C;};
uint32_t m,k,c,a,end,d,M,W,L0;std::vector<Job> jobs;std::vector<U>A;std::mutex mu;std::atomic<unsigned> nextjob{0};std::atomic<bool> all{true};
template<class T> T read(std::ifstream &f){T v;f.read((char*)&v,sizeof v);if(!f)throw 1;return v;}
U read128(std::ifstream& f){auto lo=read<uint64_t>(f),hi=read<uint64_t>(f);return (U(hi)<<64)|lo;}
uint64_t rng(uint64_t& x){uint64_t z=(x+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
U ceil_shift(U x,unsigned g){return (x+((U(1)<<g)-1))>>g;}
void run(Job J){
 unsigned z=k-J.B;std::array<uint32_t,32> pos{};std::array<uint64_t,32> p3{};p3[0]=1;U error=1;
 for(unsigned h=0;h<z;h++){if(h)p3[h]=3*p3[h-1];error+=p3[h];}
 std::vector<uint8_t> need(M,1);unsigned remaining=M;
 if(J.s<c){uint32_t P=1;for(unsigned i=0;i<J.s;i++)P*=3;if(J.s==0){need[0]=0;remaining--;}else for(uint32_t x=1;x<P;x++)if(x%3&&need[x%M]){need[x%M]=0;remaining--;}}
 unsigned target=remaining,accepted=0;uint64_t state=20261223+J.B,tries=0,ambiguous=0,only64=0,samples=0;
 std::ofstream sample("m24_sample_"+std::to_string(J.s)+".txt");
 SHA256_CTX sha;SHA256_Init(&sha);
 const uint64_t budget=700000000;
 U fixed48=0,fixed64=0;
 // Rotate the fixed z-2 positions every 65536 candidates; choose the last two
 // independently in the upper half. Exact checks make discovery strategy immaterial.
 for(;tries<budget&&remaining;tries++){
  if((tries&65535)==0){
    for(unsigned h=0;h+2<z;h++){uint32_t j;do{j=L0+rng(state)%(W/2);}while(std::find(pos.begin(),pos.begin()+h,j)!=pos.begin()+h);pos[h]=j;}
    std::sort(pos.begin(),pos.begin()+z-2);
    fixed48=J.C>>16;fixed64=J.C;
    for(unsigned h=0;h+2<z;h++){fixed48+=U(p3[h])*(A[pos[h]-L0]>>16);fixed64+=U(p3[h])*A[pos[h]-L0];}
  }
  uint32_t i=L0+W/2+rng(state)%(W-W/2),j;
  do{j=L0+W/2+rng(state)%(W-W/2);}while(i==j);
  pos[z-2]=std::min(i,j);pos[z-1]=std::max(i,j);
  U lo48=fixed48+U(p3[z-2])*(A[pos[z-2]-L0]>>16)+U(p3[z-1])*(A[pos[z-1]-L0]>>16);
  U q48=ceil_shift(lo48,48);bool clear48=q48==ceil_shift(lo48+error,48);
  uint32_t t=0;U q64=0;
  if(clear48){t=uint32_t(U(J.pm)*q48)%M;if(!need[t])continue;}
  U lo64=fixed64+U(p3[z-2])*A[pos[z-2]-L0]+U(p3[z-1])*A[pos[z-1]-L0];
  q64=ceil_shift(lo64,64);bool clear64=q64==ceil_shift(lo64+error,64);
  if(!clear64){ambiguous++;continue;}
  uint32_t t64=uint32_t(U(J.pm)*q64)%M;
  if(clear48&&t64!=t)throw 2;
  if(!clear48){only64++;t=t64;}
  if(!need[t])continue;
  need[t]=0;remaining--;accepted++;
  // digest discovery-ordered binary records (native little-endian uint32).
  SHA256_Update(&sha,&t,sizeof t); SHA256_Update(&sha,pos.data(),z*sizeof(uint32_t));
  if(accepted<=32||accepted%4096==0){sample<<t;for(unsigned h=0;h<z;h++)sample<<" "<<pos[h];sample<<"\n";samples++;}
 }
 unsigned char hash[32];SHA256_Final(hash,&sha);char hex[65];for(int i=0;i<32;i++)sprintf(hex+2*i,"%02x",hash[i]);
 {std::lock_guard<std::mutex> l(mu);std::cout<<"b="<<J.B<<" zeros="<<z<<" targeted="<<target<<" found="<<accepted<<" remaining="<<remaining<<" attempts="<<tries<<" skipped_ambiguous="<<ambiguous<<" only64="<<only64<<" subset="<<samples<<" sha256="<<hex<<std::endl;}
 if(remaining)all=false;
}
int main(){
 std::ifstream f("m24_table.bin",std::ios::binary);
 m=read<uint32_t>(f);k=read<uint32_t>(f);c=read<uint32_t>(f);a=read<uint32_t>(f);end=read<uint32_t>(f);uint32_t nj=read<uint32_t>(f);W=read<uint32_t>(f);L0=read<uint32_t>(f);M=1u<<m;d=M/4;
 for(unsigned i=0;i<nj;i++){Job J;J.s=read<uint32_t>(f);J.B=read<uint32_t>(f);J.pm=read<uint32_t>(f);J.C=read128(f);jobs.push_back(J);}
 for(unsigned i=0;i<W;i++)A.push_back(read128(f));
 std::vector<std::thread> ts;for(int w=0;w<8;w++)ts.emplace_back([]{for(;;){unsigned j=nextjob++;if(j>=jobs.size())break;run(jobs[j]);}});
 for(auto& t:ts)t.join();std::cout<<"all "<<d<<" slope classes covered: "<<(all?"True":"False")<<std::endl;
}

