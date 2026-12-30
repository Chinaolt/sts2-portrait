import subprocess,sys
for model,skins in {
 'bowlbug':{'cocoon':'bowlbugegg','goop':'bowlbugnectar','rock':'bowlbugrock','web':'bowlbugsilk'},
 'cultists':{'coral':'calcifiedcultist','slug':'dampcultist'},
 'battleworn_dummy':{'v1':'battlefriendv1','v2':'battlefriendv2','v3':'battlefriendv3'},
 'tough_egg':{'egg1':'toughegg'}
}.items():
 for skin,key in skins.items():subprocess.run([sys.executable,"pose100.py",model,skin,key],check=True)
