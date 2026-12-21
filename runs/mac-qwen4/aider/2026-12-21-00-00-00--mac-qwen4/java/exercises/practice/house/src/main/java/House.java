class House {

    private static final String[] SUBJECTS = {
        "the house that Jack built",
        "the malt",
        "the rat",
        "the cat",
        "the dog",
        "the cow with the crumpled horn",
        "the maiden all forlorn",
        "the man all tattered and torn",
        "the priest all shaven and shorn",
        "the rooster that crowed in the morn",
        "the farmer sowing his corn",
        "the horse and the hound and the horn"
    };

    private static final String[] RELATIVE_CLAUSES = {
        "that lay in",
        "that ate",
        "that killed",
        "that worried",
        "that tossed",
        "that milked",
        "that kissed",
        "that married",
        "that woke",
        "that kept",
        "that belonged to"
    };

    private static final int LAST_VERSE = SUBJECTS.length;

    String verse(int verse) {
        if (verse == 1) {
            return "This is " + SUBJECTS[0] + ".";
        }
        return "This is " + SUBJECTS[verse - 1] + " "
                + RELATIVE_CLAUSES[verse - 2] + " " + verse(verse - 1);
    }

    String verses(int startVerse, int endVerse) {
        StringBuilder verses = new StringBuilder();
        for (int i = startVerse; i <= endVerse; i++) {
            if (verses.length() > 0) {
                verses.append("\n");
            }
            verses.append(verse(i));
        }
        return verses.toString();
    }

    String sing() {
        return verses(1, LAST_VERSE);
    }

}
