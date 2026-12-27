package main

import "fmt"

func main() {
	size, inside := 800, 0
	for y := 0; y < size; y++ {
		for x := 0; x < size; x++ {
			cr := 2.0*float64(x)/float64(size) - 1.5
			ci := 2.0*float64(y)/float64(size) - 1.0
			zr, zi, k := 0.0, 0.0, 0
			for k != 200 && zr*zr+zi*zi <= 4.0 {
				zr, zi = zr*zr-zi*zi+cr, 2.0*zr*zi+ci
				k++
			}
			if k == 200 {
				inside++
			}
		}
	}
	fmt.Println(inside)
}
