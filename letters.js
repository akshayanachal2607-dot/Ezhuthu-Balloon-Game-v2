// Uyir ezhuthu (12 vowels) + Mei ezhuthu (18 consonants with pulli).
// Ovvoru letter-kum example word + pronunciation sound irukku.
window.LETTER_SETS = {
  uyir: [
    { letter: "அ", word: "அம்மா", sound: "a", wordSound: "ammaa" },
    { letter: "ஆ", word: "ஆடு", sound: "aa", wordSound: "aadu" },
    { letter: "இ", word: "இலை", sound: "i", wordSound: "ilai" },
    { letter: "ஈ", word: "ஈ", sound: "ee", wordSound: "ee" },
    { letter: "உ", word: "உரல்", sound: "u", wordSound: "ural" },
    { letter: "ஊ", word: "ஊஞ்சல்", sound: "oo", wordSound: "oonjal" },
    { letter: "எ", word: "எலி", sound: "e", wordSound: "eli" },
    { letter: "ஏ", word: "ஏணி", sound: "ae", wordSound: "aeni" },
    { letter: "ஐ", word: "ஐந்து", sound: "ai", wordSound: "aindhu" },
    { letter: "ஒ", word: "ஒட்டகம்", sound: "o", wordSound: "ottagam" },
    { letter: "ஓ", word: "ஓடம்", sound: "oa", wordSound: "oadam" },
    { letter: "ஔ", word: "ஔவையார்", sound: "au", wordSound: "auvaiyaar" },
  ],
  mei: [
    { letter: "க்", word: "பக்கம்", sound: "ik", wordSound: "pakkam" },
    { letter: "ங்", word: "சங்கு", sound: "ing", wordSound: "sangu" },
    { letter: "ச்", word: "பச்சை", sound: "ich", wordSound: "pachchai" },
    { letter: "ஞ்", word: "மஞ்சள்", sound: "inj", wordSound: "manjal" },
    { letter: "ட்", word: "பட்டம்", sound: "it", wordSound: "pattam" },
    { letter: "ண்", word: "கண்", sound: "in (hard)", wordSound: "kan" },
    { letter: "த்", word: "பத்து", sound: "ith", wordSound: "paththu" },
    { letter: "ந்", word: "பந்து", sound: "in (soft)", wordSound: "pandhu" },
    { letter: "ப்", word: "அப்பம்", sound: "ip", wordSound: "appam" },
    { letter: "ம்", word: "அம்மா", sound: "im", wordSound: "ammaa" },
    { letter: "ய்", word: "காய்", sound: "iy", wordSound: "kaai" },
    { letter: "ர்", word: "கார்", sound: "ir", wordSound: "kaar" },
    { letter: "ல்", word: "கால்", sound: "il", wordSound: "kaal" },
    { letter: "வ்", word: "செவ்வாய்", sound: "iv", wordSound: "sevvaai" },
    { letter: "ழ்", word: "வாழ்", sound: "izh", wordSound: "vaazh" },
    { letter: "ள்", word: "பள்ளி", sound: "il (hard)", wordSound: "palli" },
    { letter: "ற்", word: "காற்று", sound: "itr", wordSound: "kaatru" },
    { letter: "ன்", word: "அன்பு", sound: "in (soft)", wordSound: "anbu" },
  ],
};

window.LETTERS = window.LETTER_SETS.uyir;
