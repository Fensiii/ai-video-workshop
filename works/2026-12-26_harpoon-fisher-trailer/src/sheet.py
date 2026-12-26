import sys,glob,os;sys.path.insert(0,'/tmp/claude-0/s/559665270575/scratchpad/py')
from PIL import Image
D='/tmp/claude-0/s/559665270575/scratchpad/tr/st/';fs=sorted(glob.glob(D+'s-*.jpg'),key=lambda f:(f.split('-')[-2],int(f.split('-')[-1][:-4])))
if len(sys.argv)>1: fs=[f for f in fs if f.split('-')[-2] in sys.argv[1].split(',')]
o=Image.new('RGB',(3*560,(len(fs)+2)//3*315))
for i,f in enumerate(fs):o.paste(Image.open(f).resize((556,312)),(i%3*560,i//3*315))
o.save(D+'../sheet.png');print([os.path.basename(f) for f in fs][::3])
