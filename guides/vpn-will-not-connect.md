---
title: VPN won't connect
summary: The VPN app stops with an error, a timeout or a login failure.
order: 6
keywords: vpn fail failed error timeout login authentication connect openvpn wireguard ikev2 certificate handshake
---
## First checks
1. Open a website without the VPN to check that your internet works.
2. Check that your computer's date and time are right. A wrong clock can make certificates and login codes fail.
3. Restart the VPN app and check for an update.

## Match the message
1. **Login failed:** type the username and password again. Check whether the password expired or the account is locked.
2. **Timeout:** the network may be blocking the VPN. Try a phone hotspot. If the hotspot works, the first network is the likely cause.
3. **Certificate error:** don't click past it. Send the exact message to your IT team.
4. **WireGuard shows no handshake:** check the server address, the port and the keys with the person who gave you the configuration.

## Ask for help when
The VPN also fails on a phone hotspot. Send the exact error and the time it happened. Never send your password, private key or login code.
