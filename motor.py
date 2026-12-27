import time, socket, os, re, signal
PATH='/run/horn-motor/control'
class Motor:
    def __init__(self, pwm, direction):
        self.pwm,self.direction=pwm,direction
        self.until=self.lock=0
        self.owner=None
        self.speed=0
        self.pwm.value=0
    def stop(self,now):
        self.pwm.value=0
        if self.speed: self.lock=now+3
        self.owner=None
        self.speed=0
    def tick(self,now):
        if not self.speed: return
        if now>=self.until:
            self.stop(now)
            return
        if now>=self.until-self.ramp:
            if self.brake is None:
                self.brake=self.last
            duty=self.brake*(self.until-now)/self.ramp
        else:
            f=min(1.,(now-self.changed)/self.span)
            duty=self.base+(self.speed/100-self.base)*f
        duty=round(duty,3)
        if duty!=self.last:
            self.pwm.value=duty
            self.last=duty

    def command(self,msg,now):
        if msg=='stop':
            self.stop(now)
        else:
            self.tick(now)
        if re.fullmatch(r'K [a-f0-9]{12}',msg):
            if self.owner==msg[2:] and self.brake is None:
                self.until=now+7
        elif msg in ('slow','V 0'):
            if self.speed and self.brake is None:
                self.brake=self.last
                self.until=min(self.until,now+self.ramp)
        elif re.fullmatch(r'V ([1-9][0-9]?|100)',msg):
            if self.speed and self.brake is None:
                self.base=self.last
                self.speed=int(msg[2:])
                self.changed=now
                self.span=max(1.,self.start+self.ramp-now)
        elif msg not in ('stop','status'):
            match=re.fullmatch(r'(F|R|O) ([1-9][0-9]?|100) (1|2|3|6|10|30|C[a-f0-9]{12})',msg)
            if not match: return 'Invalid command'
            if self.speed or now<self.lock: return 'Wait for a complete stop'
            d,v,t=match.groups()
            if d=="O": d="F" if self.direction.value else "R"
            self.direction.value=int(d=='R')
            self.start=now
            self.owner=t[1:] if t.startswith("C") else None
            self.until=now+(7 if self.owner else int(t))
            self.ramp=2. if self.owner else min(2.,int(t)/3)
            self.brake=None
            self.base=self.last=0.
            self.changed=now
            self.span=self.ramp
            self.speed=int(v)
        if self.speed:
            stage='Slowing' if self.brake is not None else ('Starting' if now<self.start+self.ramp else 'Running')
            if self.owner:
                return '%s • %.1f%% PWM • %s • continuous'%(stage,self.last*100,'reverse' if self.direction.value else 'forward')
            return '%s • %.1f%% PWM • %s • %.1f s left'%(stage,self.last*100,'reverse' if self.direction.value else 'forward',self.until-now)
        return 'PWM off • waiting' if now<self.lock else 'PWM off • ready'
class SequenceInput:
    """One explicitly armed source. The first frame must have speed zero."""
    def __init__(self,motor):
        self.m=motor
        self.armed=False
        self.last_frame=None
        self.previous=None
        self.count=0
        self.frame='No signal'
        self.reason='Disarmed'
        self.started=False
        self.direction=None
        self.deadline=0

    def disarm(self,now,why,hard=False):
        self.armed=False
        self.started=False
        self.reason=why
        self.m.command('stop' if hard else 'slow',now)

    def tick(self,now):
        self.m.tick(now)
        if self.armed and now>=self.deadline:
            self.disarm(now,'Input timeout')

    def command(self,msg,now):
        self.tick(now)
        if msg=='arm':
            if not self.m.speed and now>=self.m.lock and not self.armed:
                self.armed=True
                self.reason='Waiting for zero'
                self.previous=None
                self.deadline=now+30
        elif msg in ('stop','slow','V 0'):
            self.disarm(now,'Disarmed',msg=='stop')
        elif msg not in ('status','monitor'):
            if self.armed:
                return 'xLights armed • press Stop first'
            return self.m.command(msg,now)
        if msg=='monitor':
            signal=self.frame if self.last_frame is not None and now-self.last_frame<1 else 'No signal'
            return '%s | %s | %d frames'%(self.reason,signal,self.count)
        status=self.m.command('status',now)
        return 'xLights • '+status if self.armed else status

    def receive(self,packet,now):
        self.tick(now)
        if len(packet)!=3: return
        power,direction,cut=packet
        self.count+=1
        self.last_frame=now
        self.frame='%d / %d / %d'%(power,direction,cut)
        if not self.armed: return
        if cut:
            self.disarm(now,'Channel stop',True)
            return
        speed=max(1,round(power*100/255)) if power else 0
        requested='F' if direction<64 else 'R' if direction<192 else 'O'
        if self.previous is None:
            if power: return
            self.reason='Armed'
        if not power:
            if self.started:
                self.m.command('slow',now)
                self.started=False
            if self.previous!=0: self.deadline=now+30
            self.previous=0
            return
        if self.previous==0:
            if self.m.speed or now<self.m.lock:
                self.disarm(now,'Start during lockout')
                return
            self.direction=requested
            self.m.command('%s %d C000000000000'%(requested,speed),now)
            self.started=True
            self.reason='Following'
        elif requested!=self.direction:
            self.disarm(now,'Direction changed')
            return
        elif speed!=self.previous:
            self.m.command('V %d'%speed,now)
        self.previous=speed
        self.deadline=now+0.65
        self.m.until=now+2.65

def run():
    from gpiozero import PWMOutputDevice,DigitalOutputDevice
    from gpiozero.pins.lgpio import LGPIOFactory
    factory=LGPIOFactory(chip=0)
    with PWMOutputDevice(18,frequency=500,initial_value=0,pin_factory=factory) as pwm, DigitalOutputDevice(23,initial_value=False,pin_factory=factory) as direction, socket.socket(socket.AF_UNIX) as sock:
        m=Motor(pwm,direction)
        if os.path.exists(PATH): os.unlink(PATH)
        sock.bind(PATH)
        os.chmod(PATH,0o660)
        sock.listen(4)
        import select
        seq=SequenceInput(m)
        frames=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        frames.bind(('127.0.0.1',39187))
        frames.setblocking(False)
        sock.settimeout(.02)
        def quit_now(*args): raise SystemExit
        signal.signal(signal.SIGTERM,quit_now)
        try:
            while True:
                seq.tick(time.monotonic())
                readable,_,_=select.select([sock,frames],[],[],.02)
                if frames in readable:
                    for _ in range(32):
                        try: packet,_=frames.recvfrom(16)
                        except BlockingIOError: break
                        seq.receive(packet,time.monotonic())
                if sock not in readable: continue
                try: c,_=sock.accept()
                except socket.timeout: continue
                with c:
                    c.settimeout(.05)
                    try: raw=c.makefile('rb').readline(32)
                    except OSError: continue
                    if not raw.endswith(b'\n'): continue
                    result=seq.command(raw[:-1].decode('ascii','replace'),time.monotonic())
                    try: c.sendall(result.encode()+b'\n')
                    except OSError: seq.disarm(time.monotonic(),'Socket error',True)
        finally: m.stop(time.monotonic())
if __name__=='__main__': run()
