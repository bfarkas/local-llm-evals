class House {

    private static final String[] SUBJECTS = {
        "house that Jack built.",
        "malt",
        "rat",
        "cat",
        "dog",
        "cow with the crumpled horn",
        "maiden all forlorn",
        "man all tattered and torn",
        "priest all shaven and shorn",
        "rooster that crowed in the morn",
        "farmer sowing his corn",
        "horse and the hound and the horn"
    };

    private static final String[] ACTIONS = {
        "",
        "lay in",
        "ate",
        "killed",
        "worried",
        "tossed",
        "milked",
        "kissed",
        "married",
        "woke",
        "kept",
        "belonged to"
    };

    String verse(int verse) {
        StringBuilder sb = new StringBuilder();
        sb.append("This is the ").append(SUBJECTS[verse - 1]);
        for (int i = verse - 1; i >= 1; i--) {
            sb.append(" that ").append(ACTIONS[i]).append(" the ").append(SUBJECTS[i - 1]);
        }
        return sb.toString();
    }

    String verses(int startVerse, int endVerse) {
        StringBuilder sb = new StringBuilder();
        for (int i = startVerse; i <= endVerse; i++) {
            if (i > startVerse) {
                sb.append("\n");
            }
            sb.append(verse(i));
        }
        return sb.toString();
    }

    String sing() {
        return verses(1, 12);
    }
}
