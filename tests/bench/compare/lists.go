package main

import "fmt"

func main() {
	n := 20000000
	var open []bool
	for i := 0; i <= n; i++ {
		open = append(open, true)
	}
	count := 0
	for i := 2; i <= n; i++ {
		if open[i] {
			count++
			for j := i * i; j <= n; j += i {
				open[j] = false
			}
		}
	}
	fmt.Println(count)
}
