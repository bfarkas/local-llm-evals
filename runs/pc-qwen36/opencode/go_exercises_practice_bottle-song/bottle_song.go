package bottlesong

var numberWords = []string{
	"",
	"One",
	"Two",
	"Three",
	"Four",
	"Five",
	"Six",
	"Seven",
	"Eight",
	"Nine",
	"Ten",
}

var numberWordsLower = []string{
	"",
	"one",
	"two",
	"three",
	"four",
	"five",
	"six",
	"seven",
	"eight",
	"nine",
	"ten",
}

func Recite(startBottles, takeDown int) []string {
	var result []string
	for i := 0; i < takeDown; i++ {
		bottleNum := startBottles - i
		if i > 0 {
			result = append(result, "")
		}
		result = append(result, verse(bottleNum)...)
	}
	return result
}

func verse(n int) []string {
	currentWord := numberWords[n]
	nextNum := n - 1
	nextWord := numberWordsLower[nextNum]

	bottleStr := "bottles"
	if n == 1 {
		bottleStr = "bottle"
	}

	nextBottleStr := "bottles"
	if nextNum == 1 {
		nextBottleStr = "bottle"
	}

	if nextNum == 0 {
		nextWord = "no"
	}

	return []string{
		currentWord + " green " + bottleStr + " hanging on the wall,",
		currentWord + " green " + bottleStr + " hanging on the wall,",
		"And if one green bottle should accidentally fall,",
		"There'll be " + nextWord + " green " + nextBottleStr + " hanging on the wall.",
	}
}
