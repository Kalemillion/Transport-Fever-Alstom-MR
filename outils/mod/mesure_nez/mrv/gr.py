import sys; from PIL import Image,ImageDraw
def cr(f,o,x0,y0,x1,y1,k,pas):
    im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((round((x1-x0)*k),round((y1-y0)*k)),3); d=ImageDraw.Draw(im)
    for x in range(-(-x0//pas)*pas,x1,pas): u=(x-x0)*k; d.line([(u,0),(u,im.height)],fill=(255,255,0) if x%(5*pas)==0 else (120,120,60)); d.text((u+2,1),str(x),fill=(255,60,60))
    for y in range(-(-y0//pas)*pas,y1,pas): v=(y-y0)*k; d.line([(0,v),(im.width,v)],fill=(255,255,0) if y%(5*pas)==0 else (120,120,60)); d.text((1,v+1),str(y),fill=(255,60,60))
    im.save(o,quality=92); print(o,im.size)
if __name__=='__main__': a=sys.argv; cr(a[1],a[2],*map(int,a[3:7]),float(a[7]),int(a[8]))
