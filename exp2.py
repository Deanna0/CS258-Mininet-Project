#!/usr/bin/python3


"""exp2 topology example:
        
    h1 --- s1----s2 --- h3
           |
           h2
"""

from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import Node, Host, OVSSwitch, OVSKernelSwitch, Controller, RemoteController, DefaultController
from mininet.cli import CLI
from mininet.log import setLogLevel, info
import argparse


class exp2Topo( Topo ):

    def __init__( self , **kwargs):
        "Create linear topology"
        super(exp2Topo, self).__init__(**kwargs)
        h = [h1, h2, h3] = [ self.addHost('h%d' % i) for i in range(1, 4) ]
        s = [s1, s2] = [ self.addSwitch('s%d' % i) for i in range(1, 3) ]

        # Add links for hosts & switches
        self.addLink(h[0], s[0],
                     intfNameh1='h1-eth0', intfNames1='s1-eth1') # h1 <-> s1
        self.addLink(h[1], s[0],
                     intfNameh2='h2-eth0', intfNames1='s1-eth2') # h2 <-> s1
        self.addLink(s[0], s[1],
                     intfNames1='s1-eth3', intfNames2='s2-eth1') # s1 <-> s2
        self.addLink(h[2], s[1],
                     intfNames2='s2-eth2', intfNameh3='h3-eth0') # h3 <-> s2

def main(**kwargs):

    ltopo = exp2Topo() # 2 switches & 3 hosts
    setLogLevel('info')
    net = Mininet(topo = ltopo, switch = OVSKernelSwitch, 
                controller = DefaultController,
                autoSetMacs = True
                )
    net.start()
    info('*** Starting Experiment 1:\n')
    
    for i in range(1, 3):
       hi = net['h' + str(i)]
       hi.cmd('/usr/sbin/sshd')

    info('*** Testing connectivity\n')
    net.pingAll()

    CLI( net)
    net.stop()

main()