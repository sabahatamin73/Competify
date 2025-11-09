from sqlalchemy.orm import Session
from models.product import Product
import pandas as pd
from collections import Counter
import re
import spacy
import nltk
from typing import List, Dict, Optional, Any

nlp = spacy.load("en_core_web_sm")
nltk.download("punkt")
nltk.download("wordnet")
nltk.download("stopwords")


class FeatureExtractionTool:

    def get_capabilities(self) -> Dict[str, Any]:
        return {
            "tool_name": "feature_extraction",
            "capabilities": {
                "win_features": {
                    "description": "Find features common in highly-rated products",
                    "parameters": ["category", "min_rating"]
                },
                "loss_features": {
                    "description": "Find features common in low-rated products",
                    "parameters": ["category", "max_rating"]
                },
                "compare_features": {
                    "description": "Compare high-rated vs low-rated product feature patterns",
                    "parameters": ["category", "rating_threshold"]
                }
            }
        }

    def extract_keywords(self, text):
        if not text:
            return []
        text = re.sub(r"[^\w\s]", " ", str(text)).lower()
        doc = nlp(text)
        keywords = set()

        for chunk in doc.noun_chunks:
            if 2 <= len(chunk.text.split()) <= 4:
                keywords.add(chunk.text.strip())

        for token in doc:
            if token.pos_ in {"ADJ", "NOUN"} and not token.is_stop:
                keywords.add(token.lemma_)

        return list(keywords)

    def _load_category_data(self, db: Session, category_keyword: str):
        products = db.query(Product).filter(Product.name.ilike(f"%{category_keyword}%")).all()
        if not products:
            return None

        df = pd.DataFrame([{
            "rating": float(p.rating) if p.rating else 0,
            "features": p.features,
        } for p in products])

        df["features_extracted"] = df["features"].apply(self.extract_keywords)
        return df

    def run(self, analysis_type: str, parameters: dict, db: Session):
        category = parameters.get("category", "")
        rating_threshold = float(parameters.get("rating_threshold", 4.0))
        min_rating = float(parameters.get("min_rating", 4.0))
        max_rating = float(parameters.get("max_rating", 3.0))

        df = self._load_category_data(db, category)
        if df is None:
            return {"message": f"No products found for category '{category}'"}

        if analysis_type == "win_features":
            top = df[df["rating"] >= min_rating]
            freq = Counter(f for lst in top["features_extracted"] for f in lst)
            return {"winning_features": dict(freq.most_common(15))}

        elif analysis_type == "loss_features":
            low = df[df["rating"] <= max_rating]
            freq = Counter(f for lst in low["features_extracted"] for f in lst)
            return {"negative_features": dict(freq.most_common(15))}

        elif analysis_type == "compare_features":
            high = df[df["rating"] >= rating_threshold]
            low = df[df["rating"] < rating_threshold]

            high_freq = Counter(f for lst in high["features_extracted"] for f in lst)
            low_freq = Counter(f for lst in low["features_extracted"] for f in lst)

            return {
                "winning_features": dict(high_freq.most_common(10)),
                "avoid_features": dict(low_freq.most_common(10))
            }

        else:
            raise ValueError(f"Unknown analysis type: {analysis_type}")


# tools/feature_extraction_mock.py

# import re
# from collections import Counter
# from typing import Dict, Any
# import spacy
# import nltk

# nlp = spacy.load("en_core_web_sm")
# nltk.download("punkt")
# nltk.download("wordnet")
# nltk.download("stopwords")


# class FeatureExtractionToolMock:
#     """
#     Mock version of FeatureExtractionTool that does not require a database.
#     """

#     def get_capabilities(self) -> Dict[str, Any]:
#         return {
#             "tool_name": "feature_extraction",
#             "capabilities": {
#                 "win_features": {
#                     "description": "Find features common in highly-rated products",
#                     "parameters": ["category", "min_rating"]
#                 },
#                 "loss_features": {
#                     "description": "Find features common in low-rated products",
#                     "parameters": ["category", "max_rating"]
#                 },
#                 "compare_features": {
#                     "description": "Compare high-rated vs low-rated product feature patterns",
#                     "parameters": ["category", "rating_threshold"]
#                 }
#             }
#         }

#     def extract_keywords(self, text):
#         if not text:
#             return []
#         text = re.sub(r"[^\w\s]", " ", str(text)).lower()
#         doc = nlp(text)
#         keywords = set()

#         for chunk in doc.noun_chunks:
#             if 2 <= len(chunk.text.split()) <= 4:
#                 keywords.add(chunk.text.strip())

#         for token in doc:
#             if token.pos_ in {"ADJ", "NOUN"} and not token.is_stop:
#                 keywords.add(token.lemma_)

#         return list(keywords)

#     def run(self, analysis_type: str, parameters: dict, db=None):
#         # Mock product data
#         mock_products = [
#             {
#                 "name": "Men's Leather Jacket",
#                 "rating": 4.7,
#                 "features": ["Genuine leather", "Zipper closure", "Two side pockets"]
#             },
#             {
#                 "name": "Men's Hoodie",
#                 "rating": 4.2,
#                 "features": ["Cotton", "Front pocket", "Hooded design"]
#             },
#             {
#                 "name": "Women's Dress",
#                 "rating": 3.5,
#                 "features": ["Floral print", "Sleeveless", "Knee-length"]
#             }
#         ]

#         # Extract keywords for all products
#         for product in mock_products:
#             product["features_extracted"] = self.extract_keywords(
#                 " ".join(product["features"])
#             )

#         # Run analysis based on type
#         if analysis_type == "win_features":
#             min_rating = float(parameters.get("min_rating", 4.0))
#             top = [p for p in mock_products if p["rating"] >= min_rating]
#             freq = Counter(f for p in top for f in p["features_extracted"])
#             return {"winning_features": dict(freq.most_common(15))}

#         elif analysis_type == "loss_features":
#             max_rating = float(parameters.get("max_rating", 3.0))
#             low = [p for p in mock_products if p["rating"] <= max_rating]
#             freq = Counter(f for p in low for f in p["features_extracted"])
#             return {"negative_features": dict(freq.most_common(15))}

#         elif analysis_type == "compare_features":
#             rating_threshold = float(parameters.get("rating_threshold", 4.0))
#             high = [p for p in mock_products if p["rating"] >= rating_threshold]
#             low = [p for p in mock_products if p["rating"] < rating_threshold]
#             high_freq = Counter(f for p in high for f in p["features_extracted"])
#             low_freq = Counter(f for p in low for f in p["features_extracted"])
#             return {
#                 "winning_features": dict(high_freq.most_common(10)),
#                 "avoid_features": dict(low_freq.most_common(10))
#             }

#         else:
#             return {"message": f"Unknown analysis type: {analysis_type}"}
