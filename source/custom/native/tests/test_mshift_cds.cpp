// MShift RPM and speed over CDS (engine.RPMSpeed, driving.speedActual): the DME worker stays the source until CDS
// has sent 5 RPM changes; then every CDS change (and a 250 ms refresh) is a drive_frame for the full-screen program,
// worker frames are ignored, and 1.5 s without an RPM change hands back to the worker. Error texts and
// out-of-range values are ignored.
#include "bmw_list.h"
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

uint64_t hmi_test_now=10000;
HmiTestWrite hmi_test_writes[4096];
unsigned hmi_test_write_count=0;
extern "C" int hmi_test_clock_gettime(clockid_t clock,struct timespec* out){
    uint64_t now=hmi_test_now+(clock==CLOCK_REALTIME ? 1700000000000ull : 0ull);
    out->tv_sec=now/1000;out->tv_nsec=(now%1000)*1000000;return 0;
}
extern "C" int hmi_test_open(const char*,int,...){errno=ENOENT;return -1;}
void* operator new(size_t size){void* p=malloc(size);if(!p)abort();return p;}
void operator delete(void* p) throw(){free(p);}

static bool screen_dead=false;
static unsigned screen_launches=0,restore_launches=0,kills=0;
// Never signals a real process; the stand-in program "exits" when told to.
static int test_kill(pid_t pid,int){++kills;if(pid==4242)screen_dead=true;return 0;}
#define kill test_kill
#define DIAGNOSTIC_WORKER_H
static inline bool installed_gateway(const char*,char (&host)[16]){host[0]=0;return false;}
static inline pid_t launch(const char* const* args,int,bool=false){
    if (args[1] && !strcmp(args[1],"--restore")) {++restore_launches;return 4243;}
    if (!args[1]) {++screen_launches;screen_dead=false;return 4242;}
    errno=ENOENT;return -1;
}
static inline void reap_worker(pid_t& child){if(child==4243 || (child==4242 && screen_dead) || child!=4242)child=-1;}
#define DEBUG_TRACE_H
static inline void trace_event(const char*,const char*){}
static inline void trace_start(const char*){}
static inline void trace_stop(){}
class HmiTraceCall{public:HmiTraceCall(const char*,const char*,const void*,unsigned,bool=true){}};
#ifdef HMI_RESCUE
#include "../src/hmi_rescue.h"
template<class V>static inline void trace_update(bmw::PluginApp* app,const char*,unsigned id,const V& value){rescue_write_begin();app->updateModel(id,value);rescue_write_end();}
#else
template<class V>static inline void trace_update(bmw::PluginApp* app,const char*,unsigned id,const V& value){app->updateModel(id,value);}
#endif
static inline pid_t trace_launch(const char*,const void*,const char* const* args,int output){return launch(args,output);}

#include "../src/mshift.cpp"


static int frames=-1,sender=-1;
static bool next_frame(drive_frame& f){
    drive_frame last;bool got=false;ssize_t n;
    while((n=recv(frames,&last,sizeof last,0))==sizeof last){f=last;got=true;}
    return got;
}
static void worker_frame(int rpm,int kph){
    drive_frame f;f.sampled_ms=hmi_test_now;f.rpm=rpm;f.kph=kph;
    struct sockaddr_in to;memset(&to,0,sizeof to);
    to.sin_family=AF_INET;to.sin_port=htons(DRIVE_PORT);to.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
    assert(sendto(sender,&f,sizeof f,0,reinterpret_cast<struct sockaddr*>(&to),sizeof to)==sizeof f);
}
static bool rpm(bmw::PluginApp* app,int value){
    char text[48];snprintf(text,sizeof text,"{\"RPMSpeed\":%d}",value);
    const bool ok=app->cds("engine.RPMSpeed",text);usleep(300);return ok;
}

int main(){
    sender=socket(AF_INET,SOCK_DGRAM,0);assert(sender>=0);
    frames=socket(AF_INET,SOCK_DGRAM,0);assert(frames>=0);
    struct sockaddr_in a;memset(&a,0,sizeof a);
    a.sin_family=AF_INET;a.sin_port=htons(SCREEN_FRAME_PORT);a.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
    assert(bind(frames,reinterpret_cast<struct sockaddr*>(&a),sizeof a)==0);
    assert(fcntl(frames,F_SETFL,O_NONBLOCK)==0);
    static bmw::IDispatcher dispatcher;static bmw::Bundle bundle;
    bmw::PluginApp* app=pluginAppInfo.create(dispatcher,"host-test",bundle,bundle);
    MShift* shift=static_cast<MShift*>(app);
    assert(app->onInit());
    app->advance(hmi_test_now+1200);                                  // first tick: car data subscribed
    app->event(100,11,true);app->event(100,1,true);
    app->advance(hmi_test_now+300);
    drive_frame f;
    // Fewer than 5 changes, errors and out-of-range values: still the worker.
    assert(app->cds("engine.RPMSpeed","{\"error\":400}") && app->cds("engine.RPMSpeed","{\"RPMSpeed\":20000}"));
    assert(rpm(app,800) && rpm(app,810) && rpm(app,805) && rpm(app,805));   // a repeat is no change
    assert(!shift->cdsMode() && !next_frame(f));
    // The 5th change: CDS takes over and the frame goes to the full-screen program.
    assert(app->cds("driving.speedActual","{\"speedActual\":0}"));
    assert(rpm(app,820) && rpm(app,830) && shift->cdsMode());
    assert(next_frame(f) && f.rpm==830 && f.kph==0 && f.sampled_ms==hmi_test_now);
    assert(app->cds("driving.speedActual","{\"speedActual\":57}") && next_frame(f) && f.kph==57 && f.rpm==830);
    // Worker frames are ignored, and the program is refreshed every 250 ms while RPM stands still.
    for(unsigned i=0;i<10;++i){worker_frame(4000,99);usleep(300);app->advance(hmi_test_now+100);}
    assert(shift->cdsMode() && next_frame(f) && f.rpm==830 && f.kph==57 && hmi_test_now-f.sampled_ms<=300);
    // 1.5 s without an RPM change: back to the worker; CDS frames stop.
    app->advance(hmi_test_now+1600);
    assert(!shift->cdsMode());
    next_frame(f);
    assert(app->cds("driving.speedActual","{\"speedActual\":60}") && !next_frame(f));
    // CDS has to earn it again: 5 fresh changes.
    assert(rpm(app,900) && rpm(app,910) && rpm(app,920) && rpm(app,930) && !shift->cdsMode());
    assert(rpm(app,940) && shift->cdsMode() && next_frame(f) && f.rpm==940 && f.kph==60);
    assert(app->onFinalize());pluginAppInfo.destroy(app);
    printf("MShift CDS: worker until 5 RPM changes, then CDS frames to the program (worker frames ignored, 250 ms "
           "refresh), back to the worker after 1.5 s quiet; errors and out-of-range values ignored.\n");
    close(frames);close(sender);
    return 0;
}
