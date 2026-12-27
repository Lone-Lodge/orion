package main

import "fmt"
import "strconv"

func main() {
	seen := map[string]int{}
	for i := 0; i < 3000000; i++ {
		seen["word"+strconv.Itoa(i*7919%50000)]++
	}
	total := 0
	for k, n := range seen {
		total += n * len(k)
	}
	fmt.Println(len(seen), total)
}
