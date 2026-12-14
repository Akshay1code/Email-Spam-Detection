from pickle import dump
import pandas as pd
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
import preprocessing.dataset_cleaner as dc
from preprocessing.text_cleaner import cleaner
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix

tv = TfidfVectorizer()

df = pd.read_csv("datasets/spam_ham.csv")
df = dc.dataset_cleaner(df)
df["clean_review"] = df["new_review"].apply(cleaner)
print("Text cleaning completed", flush=True)

features = df["clean_review"]
target = df["result"]

x_train,x_test,y_train,y_test = train_test_split(features,target,random_state=1,stratify=target,test_size=0.3)
x_train_vector = tv.fit_transform(x_train)
print("Vectorization completed", flush=True)

model = MultinomialNB()
model.fit(x_train_vector,y_train)
print("Model training completed", flush=True)
x_test_vector = tv.transform(x_test)
y_pred = model.predict(x_test_vector)

print(classification_report(y_test,y_pred))

print(confusion_matrix(y_test,y_pred))

f = open("models/email_detection.pkl","wb")
dump(model,f)
f.close()

f = open("models/tv_vectoriser.pkl","wb")
dump(tv,f)
f.close()


