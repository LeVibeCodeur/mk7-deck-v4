#define _GNU_SOURCE
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* Native Steam target; use the installed folder even if Steam changes cwd. */
int main(int argc, char **argv) {
    char root[PATH_MAX], data[PATH_MAX], cfg[PATH_MAX], rom[PATH_MAX], code[PATH_MAX];
    ssize_t n=readlink("/proc/self/exe", root, sizeof(root)-1);
    if(n<=0 || (size_t)n>=sizeof(root)-1) return 2;
    root[n]=0;
    char *slash=strrchr(root,'/');
    if(!slash) return 2;
    *slash=0;
    if(chdir(root)!=0) {perror("MK7 chdir"); return 3;}
    int test=argc==3 && strcmp(argv[1],"--test")==0 && argv[2][0]=='/';
    if(strlen(root)>PATH_MAX-100 || (test && strlen(argv[2])>PATH_MAX-100)) return 4;
    if(test) {
        strcpy(data,argv[2]);
        setenv("RUST_LOG","info",1);
    } else {
        strcpy(data,root);
        strcat(data,"/data");
    }
    strcpy(cfg,data); strcat(cfg,"/settings.toml");
    strcpy(rom,root); strcat(rom,"/../MK7-Deck/games/MK7.cci");
    strcpy(code,root); strcat(code,"/../MK7-Deck/lib/0004000000030700.so");
    if(setenv("MARIO_KART_7_SETTINGS_PATH",cfg,1)!=0) return 5;
    if (access(rom,R_OK)!=0 || access(code,R_OK)!=0) {perror("MK7-Deck original files"); return 6;}
    if(setenv("MK7_GPU_COPY","1",0)!=0 || setenv("MK7_PROFILE","1",1)!=0) return 7;
    char report[PATH_MAX];
    strcpy(report,data); strcat(report,"/rapport-gpu.txt");
    if(setenv("MK7_REPORT",report,1)!=0) return 8;
    char *args[]={"./app/mario-kart-7","--game",rom,"--data",data,"--recompiled",code,
                  "--fullscreen",test?"--headless":NULL,"300","--mute",NULL};
    execv(args[0],args);
    perror("MK7 exec");
    return 127;
}
