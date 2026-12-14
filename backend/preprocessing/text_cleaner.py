from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk import word_tokenize

wnl = WordNetLemmatizer()
STOP_WORDS = stopwords.words("english")
def cleaner(text):
    text = text.lower()
    text = word_tokenize(text)
    text = [t for t in text if t not in STOP_WORDS]
    text = [wnl.lemmatize(t) for t in text]
    text = ",".join(text)
    return text