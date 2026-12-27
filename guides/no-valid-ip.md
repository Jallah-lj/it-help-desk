---
title: The computer has no valid IP address
summary: The address starts with 169.254, or Windows says "no valid IP configuration".
order: 4
keywords: ip address dhcp 169.254 apipa valid configuration ipconfig renew limited
---
## What it means
Your computer asked the network for an address and got no answer. The service that gives out addresses is called DHCP, and it usually runs on the router.

## Check
1. On Windows, run `ipconfig` and look at the IPv4 address.
2. An address that starts with 169.254 means DHCP did not answer.

## Try this
1. Turn Wi-Fi off and on, or unplug the network cable and plug it in again.
2. Run `ipconfig /release`, then `ipconfig /renew`.
3. Restart the router if other devices have the same problem.
4. Check that the adapter is set to get an address automatically.

## Ask for help when
Several computers at work or school have the problem. The DHCP server may be down or out of addresses.
