#!/usr/bin/env python3
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step17/commit_local.py"
t=open(p).read()
def rep(old,new):
    global t
    assert old in t, old[:140]
    t=t.replace(old,new,1)
rep('STEP_REL=RV1_REL+"/step16"','STEP_REL=RV1_REL+"/step17"')
rep('HEAD_BEFORE="978340b2195bb5cee1ff4d907aa5d6066cce2027"','HEAD_BEFORE="708961da585d796a4e87c955e0f006bb785ff450"')
rep('PLAN_SHA="f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39"','PLAN_SHA="e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588"')
rep('GEN_SHA="8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"','GEN17_SHA="8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"')
rep('POST_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"','POST17_SHA="8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551"')
rep('HOST15_SHA="d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"','HOST16_SHA="f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f"')
rep('HOST_SHA="f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f"','HOST_SHA="bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"')
rep('OBS_SHA="d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0"','OBS_SHA="9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b"')
rep('OBS_N1_SHA="0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf"','OBS_N1_SHA="43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c"')
rep('O0O_SHA="ea72e7f681bb77f4d827dabde4b16a14270cffc4a1c96f82f990c64af258fd05"','O0O_SHA="f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0"')
rep('O2O_SHA="b711a61c655b1b2fe92036e0d38356441a85caa699fed7072cc642de793aa401"','O2O_SHA="63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925"')
rep('MESSAGE="issue-104-105 Step 16: accepted O0/O2 direct comparison, corrective report (ACT closed)"','MESSAGE="issue-104-105 Step 17: accepted 8-cell indirect matrix, corrective report (ACT closed)"')
rep('for m in ("Ретроспектива завершена","record: `completed`","Outcome (шаг 16, corrective attempt): ACCEPTED","retrospective-step16.md"):',
    'for m in ("Ретроспектива завершена","record: `completed`","Outcome (шаг 17, corrective attempt): ACCEPTED","retrospective-step17.md"):')
rep('f"{RV1_REL}/step15/src/host.cpp":HOST15_SHA,','f"{RV1_REL}/step16/src/host.cpp":HOST16_SHA,')
rep('f"{STEP_REL}/src/host.cpp":HOST_SHA,','f"{STEP_REL}/src/host.cpp":HOST_SHA,\n      f"{STEP_REL}/src/gen17.cpp":GEN17_SHA,\n      f"{STEP_REL}/ir/post-lowering.ll":POST17_SHA,')
rep('f"{RV1_REL}/step9/src/gen.cpp":GEN_SHA,\n      f"{RV1_REL}/step9/ir/post-lowering.ll":POST_SHA}','f"{RV1_REL}/step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",\n      f"{RV1_REL}/step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"}')
rep('for lg in ("external-checkpoint-copy-boundary-step16.log","external-checkpoint-copy-freeze-step16.log","external-checkpoint-copy-corrective-step16.log"):',
    'for lg in ("external-checkpoint-copy-boundary-step17.log","external-checkpoint-copy-freeze-step17.log","external-checkpoint-copy-corrective-step17.log"):')
# exclude ir/gen ELF binary from walk
rep('''            if fn.startswith("core") or fn.endswith(".core"): continue''',
    '''            if fn.startswith("core") or fn.endswith(".core"): continue
            if rel.endswith("/ir/gen"): continue''')
open(p,"w").write(t)
print("patched commit script")
