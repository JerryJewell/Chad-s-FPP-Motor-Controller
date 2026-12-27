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
    def test_reverse_rejected(self):
        self.start()
        self.s.receive(bytes([51,128,0]),3.1)
        self.assertFalse(self.s.armed)
        self.assertEqual(self.m.direction.value,0)
        self.s.tick(5.2)
        self.assertFalse(self.m.speed)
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
