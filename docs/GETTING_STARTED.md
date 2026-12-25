# शुरुआत करें / Getting Started

Ashtadhyayi (अष्टाध्यायी) एक प्रयोगात्मक भाषा है जिसके शब्द देवनागरी में हैं।
यह अभी छोटी है और इसमें पाणिनि का कोई व्याकरण-नियम लागू नहीं है।

*Ashtadhyayi is an experimental language with Devanagari keywords. It is still
small, and it does not implement any Paninian grammar rule.*

## 1. क्या चाहिए / What you need

Python 3.10 या नया, और इस repository की एक कॉपी।
*Python 3.10 or newer, and a copy of this repository.*

अभी ये फ़ाइलें `phase-1.2-learning-examples` branch पर हैं।
*For now these files are on the `phase-1.2-learning-examples` branch.*

### कंप्यूटर / Computer

```bash
git clone -b phase-1.2-learning-examples https://github.com/Angry-DiNO/Ashtadhyayi.git
cd Ashtadhyayi
python -m pip install .
ashtadhyayi examples/learn/01_hello.ash
```

### Android (Termux)

Termux को F-Droid या उसके GitHub पेज से लें। *Get Termux from F-Droid or its GitHub page.*

```bash
pkg update
pkg install python git nano
git clone -b phase-1.2-learning-examples https://github.com/Angry-DiNO/Ashtadhyayi.git
cd Ashtadhyayi
python -m pip install .
ashtadhyayi examples/learn/01_hello.ash
```

`pip install` न चले तो बिना install के चलाएँ / *If `pip install` fails, run without installing:*

```bash
PYTHONPATH=src python -m ashtadhyayi examples/learn/01_hello.ash
```

## 2. अपना पहला प्रोग्राम / Your first program

1. फ़ाइल खोलें / *Open a file:* `nano pehla.ash`
2. नीचे का कोड लिखें या paste करें / *Type or paste the code below.*
3. सेव करें: `Ctrl+O`, `Enter`, फिर `Ctrl+X` (Termux में `Ctrl` नीचे की key-row में है)।
   *Save with `Ctrl+O`, `Enter`, then `Ctrl+X`. Termux has `Ctrl` in its extra key row.*
4. चलाएँ / *Run:* `ashtadhyayi pehla.ash`

```ash
मुद्रय("नमस्ते संसार!")
```
```text
नमस्ते संसार!
```

फ़ाइल का नाम `.ash` पर खत्म होना चाहिए और UTF-8 में सेव होनी चाहिए।
*The name must end in `.ash` and the file must be UTF-8.*

### टाइप करते समय ध्यान दें / Typing tips

- `मानः` और `कार्यक्रमः` के अंत में **विसर्ग** `ः` है, कोलन `:` नहीं।
  *These end in a visarga, not a colon.*
- `कार्यम्` और `सत्यम्` के अंत में हलन्त `्` है। *These end in a virama.*
- कोड में `"` सीधे उद्धरण-चिह्न हों, घुमावदार `“ ”` नहीं। *Use straight quotes.*
- Termux देवनागरी की मात्राएँ कभी-कभी टेढ़ी दिखाता है। तब किसी Android text editor में
  लिखें। `termux-setup-storage` चलाने के बाद फ़ोन की फ़ाइलें `~/storage/shared/` में
  मिलती हैं।
  *Terminals can draw Devanagari badly. You can write in an Android text editor
  and, after `termux-setup-storage`, open the file under `~/storage/shared/`.*

## 3. कदम-दर-कदम / Step by step

इस पेज के उदाहरण `a.ash` नाम से सेव मानकर हैं। *Examples assume the file is `a.ash`.*

### 3.1 चर और प्रकार / Variables and types

`मानः` से नया चर बनता है; `#` के बाद टिप्पणी होती है।
*`मानः` declares a variable; `#` starts a comment.*

```ash
मानः नाम = "सीता"     # string
मानः आयु = २०          # integer
मानः भार = 52.5        # decimal
मानः छात्र = सत्यम्     # boolean
मानः पता = रिक्तम्      # null
मुद्रय(नाम, आयु, भार, छात्र, पता)
```
```text
सीता 20 52.5 सत्यम् रिक्तम्
```

अंक `१२३` या `123` दोनों लिख सकते हैं (एक ही संख्या में मिलाएँ नहीं)। छपते ASCII में हैं।
*Write either digit script, but do not mix them in one number. Output uses ASCII digits.*

### 3.2 गणित / Arithmetic

```ash
मुद्रय(७ + २, ७ - २, ७ * २, ७ / २, ७ % २)
```
```text
9 5 14 3.5 1
```

### 3.3 यदि / अन्यथा (if / else)

तुलना: `== != < <= > >=` । शर्तें जोड़ें: `च` (and), `वा` (or), `न` (not)।

```ash
मानः ताप = ३५
यदि (ताप > ३०) {
    मुद्रय("गर्मी")
} अन्यथा यदि (ताप > १५) {
    मुद्रय("सुहावना")
} अन्यथा {
    मुद्रय("ठंड")
}
```
```text
गर्मी
```

### 3.4 लूप / Loops

```ash
मानः क = ३
यावत् (क > ०) {
    मुद्रय(क)
    क = क - १
}
```
```text
3
2
1
```

### 3.5 फलन / Functions

```ash
कार्यम् दुगुना(क) {
    प्रत्यर्पय क * २
}
मुद्रय(दुगुना(२१))
```
```text
42
```

### 3.6 पुनरावर्तन / Recursion

```ash
कार्यम् योग(क) {
    यदि (क == ०) { प्रत्यर्पय ० }
    प्रत्यर्पय क + योग(क - १)
}
मुद्रय(योग(१०))
```
```text
55
```

फलन एक-दूसरे के अंदर अधिकतम 200 स्तर तक जा सकते हैं (`--max-depth`)।
*Calls can nest 200 deep by default.*

## 4. त्रुटियाँ / Errors

भाषा में त्रुटि **पकड़ने** (try/catch) का कोई तरीका **नहीं** है। गलती होने पर प्रोग्राम
रुकता है और फ़ाइल:पंक्ति:स्तंभ बताता है।
*There is **no** way to catch errors. The program stops and reports file:line:column.*

रोकथाम: पहले शर्त जाँचें। *Check before you act:*

```ash
मानः भाजक = ०
यदि (भाजक == ०) {
    मुद्रय("शून्य से भाग नहीं")
} अन्यथा {
    मुद्रय(१० / भाजक)
}
```
```text
शून्य से भाग नहीं
```

पाठ और संख्या `+` से नहीं जुड़ते; अल्पविराम लगाएँ। *Text `+` number fails; use a comma.*

```ash
मुद्रय("आयु: " + २०)
```
```text
a.ash:1:16: runtime error: '+' does not work on these types
```

गलत नाम पर पहले चेतावनी, फिर त्रुटि / *A wrong name gives a warning, then an error:*

```ash
मानः संख्या = १
मुद्रय(सख्या)
```
```text
a.ash:2:8: warning: undefined variable 'सख्या'
a.ash:2:8: runtime error: undefined variable 'सख्या'
```

`ashtadhyayi --strict a.ash` चेतावनी को त्रुटि मानता है और कुछ नहीं चलाता।
*Strict mode treats warnings as errors and runs nothing.*

कभी न रुकने वाला लूप 10,000,000 कदम पर रोका जाता है (`--max-steps`)।
*An endless loop is stopped after 10,000,000 steps.*

## 5. आगे / Next

`examples/learn/` के 12 प्रोग्राम क्रम से चलाएँ, फिर उन्हें बदलकर देखें।
*Run the 12 programs in order, then change them.*

अभ्यास / *Practice:* 9 का पहाड़ा; 1 से 100 तक सम संख्याओं का योग।

जो अभी नहीं है: [MISSING_FEATURES.md](MISSING_FEATURES.md).
पूरी परिभाषा / *Full definition:* [LANGUAGE_SPEC.md](LANGUAGE_SPEC.md).
