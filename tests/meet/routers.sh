#!/usr/bin/env bash
# Two homes with a router each and an internet between them, all within this computer:
# routers.sh <folder with play and helpers.js>. The one who runs it has to be root on Linux,
# with `ip` and `iptables`. Nobody can come in to either home that has not been written to.
#
#   the friend's router      what it gives each new receiver     do they meet?
#   as at most homes         the same port                       yes, with a finder
#   as at some firms         another port each time              no, and the friend is told so
set -u
cd "$1" || exit 1
out=orion-out$$ fail=0
spaces="$out orion-a$$ orion-b$$ orion-ra$$ orion-rb$$"
trap 'kill $(jobs -p) 2>/dev/null; for s in $spaces; do ip netns del $s 2>/dev/null; done' EXIT
for s in $spaces; do ip netns add "$s" && ip -n "$s" link set lo up || exit 1; done
ip -n "$out" link add net type bridge
ip -n "$out" addr add 203.0.113.10/24 dev net
ip -n "$out" link set net up
n=1
for home in a b; do
    h=orion-$home$$ r=orion-r$home$$
    ip -n "$h" link add door type veth peer name in netns "$r"
    ip -n "$r" link add out type veth peer name "to-$home" netns "$out"
    ip -n "$out" link set "to-$home" master net up
    ip -n "$h" addr add "10.$n.0.2/24" dev door; ip -n "$h" link set door up
    ip -n "$r" addr add "10.$n.0.1/24" dev in; ip -n "$r" link set in up
    ip -n "$r" addr add "203.0.113.$n/24" dev out; ip -n "$r" link set out up
    ip -n "$h" route add default via "10.$n.0.1"
    ip netns exec "$r" sh -c 'echo 1 > /proc/sys/net/ipv4/ip_forward'
    ip netns exec "$r" iptables -t nat -A POSTROUTING -o out -j MASQUERADE
    # As routers do. Without it Linux remembers who knocked, and gives another port to them.
    ip netns exec "$r" iptables -A INPUT -i out -j DROP
    n=$((n + 1))
done
# One letter in ten is lost on its way in to the first home.
ip netns exec "orion-ra$$" iptables -A FORWARD -i out -m statistic --mode random --probability 0.1 -j DROP

ip netns exec "$out" node helpers.js 203.0.113.10 > outside.txt &
sleep 0.6
ports=$(head -1 outside.txt)
meets() { # folder, help, what the friend is to come to
    local host
    mkdir -p "$1"; cd "$1" || exit 1
    rm -f code.txt reply.txt
    ip netns exec "orion-a$$" ../play invite "$2:$ports" 14 > host.txt & host=$!
    for _i in $(seq 100); do [ -s code.txt ] && break; sleep 0.1; done
    ip netns exec "orion-b$$" ../play come "$2:$ports" 11 > guest.txt
    wait $host
    grep -q "$3" guest.txt || { echo "  FAIL  $1: $(cat guest.txt) / $(cat host.txt)"; return 1; }
}
meets code code "strayed 0, linked" & one=$!
meets finder finder "strayed 0, linked" & two=$!
meets none none "alone" & three=$!
for it in $one $two $three; do wait $it || fail=1; done
ip netns exec "orion-rb$$" iptables -t nat -F
ip netns exec "orion-rb$$" iptables -t nat -A POSTROUTING -o out -j MASQUERADE --random-fully
meets firm code "no way through" || fail=1
[ $fail = 0 ] && echo "routers: two homes meet through theirs, with a code and by hand"
exit $fail
