---
title: VPN connects but websites don't open
summary: The VPN says "Connected", but pages don't load.
order: 5
keywords: vpn connected no internet websites pages load browse openvpn wireguard ikev2
---
## First checks
1. Disconnect the VPN and open a website. If it still fails, the problem is your internet connection, not the VPN.
2. Reconnect the VPN and try two different websites.

## Find the cause
1. With the VPN connected, run `ping 1.1.1.1`. Some networks block ping, so also try the next step.
2. Run `nslookup example.com`.
3. If the ping works but `nslookup` fails, the cause is probably DNS. The VPN may be giving your computer a DNS server it can't reach.
4. If both fail, traffic isn't getting through the VPN. The cause may be a route, a firewall rule or the VPN server.

## Try this
1. On Windows, run `ipconfig /flushdns`, then reconnect the VPN.
2. Close any second VPN app, because two VPNs can change the same routes.
3. If small pages open but large ones hang, the VPN's MTU may be too high. Ask your VPN administrator to check it.

## Ask for help when
It is a work or school VPN. Don't change its DNS or routes yourself. Send your IT team the time, the VPN app's name and the results of the two commands.
