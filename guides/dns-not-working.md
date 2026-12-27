---
title: Websites don't open because of DNS
summary: The browser says "DNS_PROBE_FINISHED" or "server not found".
order: 3
keywords: dns probe finished nxdomain server not found name resolve nslookup website address domain
---
## What DNS does
DNS turns a name such as example.com into an IP address. When it fails, the internet can be working and websites still won't open.

## Check that it is DNS
1. Try another website. If only one fails, that website may have the problem.
2. Run `nslookup example.com`. An error or a timeout points to DNS.
3. Run `nslookup example.com 1.1.1.1`. If this works and step 2 failed, your usual DNS server is the likely problem.

## Try this
1. On Windows, run `ipconfig /flushdns`, then restart the browser.
2. Restart your router if other devices have the same problem.
3. On your own home computer, you can set the DNS server to 1.1.1.1 or 8.8.8.8 in the network settings. Write down the old setting first.

## Ask for help when
It is a work or school computer. Changing DNS there can stop internal websites from opening.
