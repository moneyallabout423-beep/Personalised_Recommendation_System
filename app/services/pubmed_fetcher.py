import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import time
import json
from config import Config

class PubMedFetcher:
    """Service for fetching articles from PubMed"""
    
    def __init__(self):
        self.base_url = Config.PUBMED_BASE_URL
        self.api_key = Config.PUBMED_API_KEY
        self.rate_limit = 1.0 / Config.MAX_REQUESTS_PER_SECOND
        self.last_request_time = 0
    
    def _rate_limit_check(self):
        """Ensure we don't exceed rate limits"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        if time_since_last_request < self.rate_limit:
            time.sleep(self.rate_limit - time_since_last_request)
        self.last_request_time = time.time()
    
    def search_articles(self, query, max_results=20):
        """Search PubMed for articles"""
        self._rate_limit_check()
        
        search_url = f"{self.base_url}esearch.fcgi"
        params = {
            'db': 'pubmed',
            'term': query,
            'retmax': max_results,
            'retmode': 'json',
            'sort': 'relevance'
        }
        
        if self.api_key:
            params['api_key'] = self.api_key
        
        try:
            response = requests.get(search_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error searching articles: {e}")
            return None
    
    def fetch_article_details(self, id_list):
        """Fetch detailed information for articles"""
        if not id_list:
            return []
        
        self._rate_limit_check()
        
        fetch_url = f"{self.base_url}efetch.fcgi"
        params = {
            'db': 'pubmed',
            'id': ','.join(id_list) if isinstance(id_list, list) else id_list,
            'rettype': 'abstract',
            'retmode': 'xml'
        }
        
        if self.api_key:
            params['api_key'] = self.api_key
        
        try:
            response = requests.get(fetch_url, params=params)
            response.raise_for_status()
            return self._parse_articles_xml(response.text)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching article details: {e}")
            return []
    
    def _parse_articles_xml(self, xml_content):
        """Parse XML response to extract article information"""
        articles = []
        
        try:
            root = ET.fromstring(xml_content)
            
            for article in root.findall('.//PubmedArticle'):
                article_data = {}
                
                # Extract PMID
                pmid = article.find('.//PMID')
                article_data['id'] = pmid.text if pmid is not None else None
                
                # Extract title
                title = article.find('.//ArticleTitle')
                article_data['title'] = title.text if title is not None else 'No title'
                
                # Extract abstract
                abstract_texts = []
                abstract = article.find('.//Abstract')
                if abstract is not None:
                    for abstract_text in abstract.findall('.//AbstractText'):
                        if abstract_text.text:
                            abstract_texts.append(abstract_text.text)
                article_data['abstract'] = ' '.join(abstract_texts)
                
                # Extract authors
                authors = []
                for author in article.findall('.//Author'):
                    last_name = author.find('LastName')
                    fore_name = author.find('ForeName')
                    if last_name is not None and fore_name is not None:
                        authors.append(f"{fore_name.text} {last_name.text}")
                article_data['authors'] = authors
                
                # Extract journal
                journal = article.find('.//Journal/Title')
                article_data['journal'] = journal.text if journal is not None else None
                
                # Extract publication date
                pub_date = article.find('.//PubDate')
                if pub_date is not None:
                    year = pub_date.find('Year')
                    month = pub_date.find('Month')
                    day = pub_date.find('Day')
                    
                    if year is not None:
                        date_str = year.text
                        if month is not None:
                            date_str += f"-{month.text}"
                        if day is not None:
                            date_str += f"-{day.text}"
                        try:
                            article_data['publication_date'] = datetime.strptime(
                                date_str, '%Y-%b-%d' if month is not None and not month.text.isdigit() else '%Y-%m-%d'
                            )
                        except:
                            article_data['publication_date'] = None
                
                # Extract keywords
                keywords = []
                for keyword in article.findall('.//Keyword'):
                    if keyword.text:
                        keywords.append(keyword.text)
                article_data['keywords'] = keywords
                
                articles.append(article_data)
                
        except ET.ParseError as e:
            print(f"Error parsing XML: {e}")
        
        return articles
    
    def search_by_cycle_phase(self, phase):
        """Search articles specific to menstrual cycle phase"""
        phase_queries = {
            'menstrual': 'menstruation period cramps bleeding women',
            'follicular': 'follicular phase estrogen energy women health',
            'ovulatory': 'ovulation fertility LH surge women',
            'luteal': 'luteal phase PMS progesterone symptoms women'
        }
        
        query = phase_queries.get(phase, 'menstrual cycle women health')
        return self.search_articles(query, max_results=30)
    
    def search_by_symptoms(self, symptoms):
        """Search articles based on symptoms"""
        symptom_keywords = {
            'cramps': 'menstrual cramps dysmenorrhea pain relief',
            'mood_swings': 'PMS mood changes hormonal fluctuations',
            'fatigue': 'menstrual fatigue iron deficiency anemia',
            'bloating': 'menstrual bloating water retention',
            'headache': 'menstrual migraine hormonal headache',
            'acne': 'hormonal acne menstrual cycle skin'
        }
        
        query_parts = []
        for symptom in symptoms:
            if symptom in symptom_keywords:
                query_parts.append(symptom_keywords[symptom])
        
        query = ' OR '.join(query_parts) if query_parts else 'women health'
        return self.search_articles(query, max_results=30)