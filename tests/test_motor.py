import unittest
from motor import Motor,SequenceInput

class Pin:
    value=0
class Bench(unittest.TestCase):
    def setUp(self):
        self.m=Motor(Pin(),Pin())
        self.s=SequenceInput(self.m)
    def start(self):
        self.s.command('arm',0)
        self.s.receive(bytes(3),0)
        for i in range(1,61):
            self.s.receive(bytes([51,0,0]),i/20)
        self.assertEqual(self.m.last,.2)
    def test_no_start(self):
        self.s.receive(bytes([255,0,0]),0)
        self.s.command('arm',1)
        self.s.receive(bytes([255,0,0]),2)
        self.assertFalse(self.m.speed)
    def test_auto_reverse(self):
        self.start()
        for i in range(31,111):
            self.s.receive(bytes([51,128]),i/10)
            if i<81: self.assertEqual(self.m.direction.value,0)
            if 51<=i<=81: self.assertEqual(self.m.pwm.value,0)
        self.assertEqual(self.m.direction.value,1)
        self.assertEqual(self.m.pwm.value,.2)
    def test_cancel_reverse(self):
        for action in ['stop','slow','zero','timeout','cut']:
            self.setUp()
            self.start()
            self.s.receive(bytes([51,128]),3.1)
            if action=='zero': self.s.receive(bytes(2),3.2)
            elif action=='cut': self.s.receive(bytes([0,0,1]),3.2)
            elif action!='timeout': self.s.command(action,3.2)
            for i in range(33,111):
                self.s.tick(i/10)
            self.assertFalse(self.m.speed)
            self.assertFalse(self.m.direction.value)
    def test_config(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as d:
            p=Path(d)/'config.json'
            s=SequenceInput(Motor(Pin(),Pin(),p))
            self.assertIn('Invalid',s.command('config 0 1 2 80 40 0',0))
            self.assertEqual(s.command('config 1 3 4 10 40 1',0),'Settings saved')
            m=Motor(Pin(),Pin(),p)
            s=SequenceInput(m)
            s.command('F 90 C123456789abc',0)
            self.assertIn('Stop',s.command('config 1 1 1 0 100 0',.1))
            s.tick(1)
            self.assertEqual((m.pwm.value,m.direction.value),(.4,1))
            s.command('V 1',1)
            s.tick(2)
            self.assertEqual(m.pwm.value,.1)
            s.command('slow',2)
            s.tick(3.5)
            self.assertEqual(m.pwm.value,.05)
            s.tick(5)
            self.assertEqual(m.lock,9)
    def test_opposite_cue(self):
        self.start()
        for i in range(31,160):
            self.s.receive(bytes([51,255]),i/10)
        self.assertEqual((self.m.direction.value,self.m.pwm.value),(1,.2))
    def test_timeout(self):
        self.start()
        self.s.tick(3.7)
        self.assertFalse(self.s.armed)
        self.s.tick(5.8)
        self.assertFalse(self.m.speed)
    def test_cut_latches(self):
        self.start()
        self.s.receive(bytes([51,0,1]),3.1)
        self.assertEqual(self.m.pwm.value,0)
        self.s.receive(bytes([51,0,0]),7)
        self.assertFalse(self.m.speed)
    def test_manual(self):
        self.s.command('F 20 6',0)
        self.s.tick(2)
        self.assertEqual(self.m.last,.2)
        self.s.command('V 40',2)
        self.s.tick(3)
        self.assertEqual(self.m.last,.4)
        self.s.tick(6)
        self.assertFalse(self.m.speed)
        self.s.command('O 20 3',7)
        self.assertFalse(self.m.speed)
        self.s.command('O 20 3',10)
        self.assertEqual(self.m.direction.value,1)
    def test_held_opposite(self):
        self.start()
        self.s.receive(bytes(3),3.1)
        for i in range(63,165): self.s.receive(bytes(3),i/20)
        for i in range(165,225):
            self.s.receive(bytes([51,255,0]),i/20)
            self.assertEqual(self.m.direction.value,1)
    def test_manual_stop(self):
        self.start()
        self.s.command('slow',3.1)
        self.s.receive(bytes([255,0,0]),3.3)
        self.assertFalse(self.s.armed)
        self.s.tick(5.2)
        self.assertEqual(self.m.pwm.value,0)
