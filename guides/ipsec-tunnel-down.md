---
title: IPsec tunnel between two sites is down
summary: For administrators. Two offices can't reach each other through the tunnel.
order: 8
keywords: ipsec tunnel site ikev2 phase firewall psk pre-shared key office administrator subnet proposal
---
## First checks
1. Check that both sites have internet and can reach each other's public address.
2. Ask whether anyone changed a firewall, a public IP address or a key recently.
3. Read the logs on both sides. The side that receives the connection often shows the clearer reason.

## Match the stage that fails
1. **No answer at all:** check that UDP ports 500 and 4500 are allowed. Without NAT, IPsec also needs ESP, which is IP protocol 50.
2. **The first stage fails (IKE):** compare the IKE version, encryption, hash, Diffie-Hellman group, peer identity and pre-shared key.
3. **The second stage fails (the IPsec or child SA):** compare the encryption settings, PFS and the local and remote subnets. The subnets must mirror each other.
4. **The tunnel is up but no traffic passes:** check routes, firewall rules, and that NAT is not changing the tunnel's traffic.

## Be careful
Save the current configuration before you change it, and change one setting at a time. Never share the pre-shared key in a ticket or a chat.
