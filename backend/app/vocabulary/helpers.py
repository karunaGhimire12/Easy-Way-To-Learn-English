#backend/app/vocabulary/helpers.py

from difflib import get_close_matches

#Extract data from api and transform data
def extract_definitions(api_data:list)-> list:
    extracted=[]


    for entry in api_data or []:
        for meaning in entry.get("meanings") or []:
            part_of_speech=meaning.get("partOfSpeech")


            for item in meaning.get("definitions") or []:
                definition = item.get("definition")

                if not definition:
                    continue


                extracted.append({
                     "part_of_speech": part_of_speech,
                    "definition": definition,
                    "example_sentence": item.get("example")
                })
    return extracted



def extract_pronunciations(api_data:list)->list:
    extracted=[]


    for entry in api_data or []:
        for phonetic in entry.get("phonetics") or {}:
            license_data=phonetic.get("license") or {}
            audio_url=phonetic.get("audio")

            if not phonetic.get("text") and not audio_url:
                continue

            accent=None

            if audio_url:
                if "-uk." in audio_url:
                    accent = "UK"

                elif "-us." in audio_url:
                    accent="US"

            extracted.append({
                "ipa": phonetic.get("text"),
                "pronunciation_guide": None,
                "audio_url": audio_url or None,
                "accent": accent,
                "audio_source_url": phonetic.get("sourceUrl"),
                "audio_license_name": license_data.get("name"),
                "audio_license_url": license_data.get("url")
            })


    return extracted



def extract_relations(api_data:list)->list:
    extracted=[]
    seen=set()

    for entry in api_data or []:
        for meaning in entry.get("meanings") or []:
            #menaing level synonyms and antonyms 

            relation_groups={
                "synonym":meaning.get("synonyms") or [],
                "antonym":meaning.get("antonyms") or []
            }

            #Definition level synonym and antonyms

            for item in entry.get("Definitions") or []:
                relation_groups["synonym"].extend(
                    item.get("synonyms") or []
                )

                relation_groups["antonym"].extend(
                    item.get("antonyms") or []
                )



            for relation_type, words in relation_groups.items():
                for related_word in words:

                    normalized_word = related_word.strip().lower()

                    if not normalized_word:
                        continue

                    key = (normalized_word, relation_type)

                    if key in seen:
                        continue

                    seen.add(key)

                    extracted.append({
                        "related_word": normalized_word,
                        "relation_type": relation_type
                    })

    return extracted



def process_word_data(api_data:list)->dict|None :
    if not api_data  :
        return None


    word=api_data[0].get("word")

    if not word:
        return None


    return{
        "word":word,
        "definitions":extract_definitions(api_data),
        "pronunciations":extract_pronunciations(api_data),
        "relations":extract_relations(api_data)
    }


#suggest similar word to user when user make mistake during typing spelling 

def suggest_similar_words(search_word:str,available_words:list[str]):
    search_word=search_word.strip().lower()


    suggestions=get_close_matches(
        search_word,
        available_words,
        n=3,
        cutoff=0.6
    )


    return suggestions



# suggestions = suggest_similar_words(
#     "beutiful",
#     ["beautiful", "beauty", "beneficial", "butterfly"]
# )

# print(suggestions)