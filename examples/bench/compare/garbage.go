package main

import "fmt"
import "strconv"

func main() {
	total := 0
	for i := 0; i < 10000000; i++ {
		xs := []int{i, i + 1, i + 2, i + 3}
		name := "item " + strconv.Itoa(i)
		total += xs[i%4] + len(name)
	}
	fmt.Println(total)
}
