#include "tout.hpp"
using namespace strucpp;
static FB_TREUIL fb;
extern "C" void cycle(const double*e,double*s,long long t){
 __CURRENT_TIME_NS=t;
 fb.XMISESOUSTENSION=e[0]>0;fb.XMONTEE=e[1]>0;fb.XDESCENTE=e[2]>0;fb.XACQUIT=e[3]>0;fb.XDISJONCTEURFERME=e[4]>0;fb.XFREINSERRE=e[5]>0;fb.RUBUS=e[6];fb.RVITESSE=e[7];fb.RTDISSIPATEUR=e[8];
 fb();
 double v[]={(double)(bool)fb.XCONTACTEUR,(double)(bool)fb.XPONTAGE,(double)(bool)fb.XVALIDATION,(double)(bool)fb.XDESSERRAGE,(double)(bool)fb.XVENTILATEUR,(double)fb.RCONSIGNE,(double)(int)fb.IETAPE,(double)(bool)fb.XDEFSURTENSION,(double)(bool)fb.XDEFSOUSTENSION,(double)(bool)fb.XDEFDISJONCTEUR,(double)(bool)fb.XDEFTEMPERATURE,(double)(bool)fb.XDEFPRECHARGE,(double)(bool)fb.XALARMETEMPERATURE};
 for(int i=0;i<13;i++)s[i]=v[i];}
extern "C" void raz(){fb=FB_TREUIL();}
