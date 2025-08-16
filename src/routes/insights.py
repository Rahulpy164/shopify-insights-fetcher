from flask import Blueprint, request, jsonify
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

insights_bp = Blueprint("insights", __name__)

def find_policy_links(soup, keywords):
    links = {}
    for a_tag in soup.find_all("a", href=True):
        for keyword in keywords:
            if keyword in a_tag["href"].lower() or keyword in a_tag.get_text().lower():
                links[keyword] = a_tag["href"]
    return links

def extract_contact_details(soup):
    contact_details = {"emails": [], "phone_numbers": []}
    # Email regex
    emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", soup.get_text())
    contact_details["emails"] = list(set(emails))

    # Phone number regex (basic, might need refinement for international numbers)
    phone_numbers = re.findall(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", soup.get_text())
    contact_details["phone_numbers"] = list(set(phone_numbers))
    return contact_details

def extract_social_handles(soup):
    social_handles = {}
    social_platforms = {
        "instagram": ["instagram.com"],
        "facebook": ["facebook.com"],
        "tiktok": ["tiktok.com"],
        "twitter": ["twitter.com", "x.com"],
        "youtube": ["youtube.com"],
        "linkedin": ["linkedin.com"]
    }

    for a_tag in soup.find_all("a", href=True):
        for platform, domains in social_platforms.items():
            for domain in domains:
                if domain in a_tag["href"]:
                    social_handles[platform] = a_tag["href"]
                    break 
            if platform in social_handles: 
                break
    return social_handles

@insights_bp.route("/fetch_insights", methods=["GET"])
def fetch_insights():
    website_url = request.args.get("website_url")
    if not website_url:
        return jsonify({"error": "website_url parameter is missing"}), 400

    if not website_url.startswith("http"): 
        website_url = "https://" + website_url

    try:
        products_url = urljoin(website_url, "/products.json")
        products_response = requests.get(products_url)
        products_response.raise_for_status()  
        product_catalog = products_response.json()

        brand_insights = {
            "product_catalog": product_catalog,
            "hero_products": [],
            "privacy_policy": "",
            "return_refund_policies": "",
            "faqs": [],
            "social_handles": {},
            "contact_details": {},
            "about_brand": "",
            "important_links": {}
        }

        main_page_response = requests.get(website_url)
        main_page_response.raise_for_status()
        soup = BeautifulSoup(main_page_response.text, "html.parser")

        hero_products_elements = soup.find_all(class_="product-card") 
        for product_element in hero_products_elements:
            title_element = product_element.find(class_="product-card__title")
            price_element = product_element.find(class_="price-item--regular")
            if title_element and price_element:
                brand_insights["hero_products"].append({
                    "title": title_element.get_text(strip=True),
                    "price": price_element.get_text(strip=True)
                })

        policy_keywords = {"privacy": "privacy_policy", "refund": "return_refund_policies"}
        for keyword, insight_key in policy_keywords.items():
            link_found = find_policy_links(soup, [keyword])
            if link_found:
                policy_page_url = urljoin(website_url, link_found[list(link_found.keys())[0]])
                try:
                    policy_page_response = requests.get(policy_page_url)
                    policy_page_response.raise_for_status()
                    policy_soup = BeautifulSoup(policy_page_response.text, "html.parser")
                    content = policy_soup.find("div", class_="rte") or policy_soup.find("article") or policy_soup.find("body")
                    if content:
                        brand_insights[insight_key] = content.get_text(separator="\n", strip=True)
                except requests.exceptions.RequestException as req_err:
                    print(f"RequestException for {policy_page_url}: {req_err}") # Added logging
                    brand_insights[insight_key] = f"Link found but could not fetch content: {policy_page_url}"
            else:
                brand_insights[insight_key] = "Not found"

        faq_links = find_policy_links(soup, ["faq", "faqs", "frequently-asked-questions"])
        if faq_links:
            faq_page_url = urljoin(website_url, faq_links[list(faq_links.keys())[0]])
            try:
                faq_page_response = requests.get(faq_page_url)
                faq_page_response.raise_for_status()
                faq_soup = BeautifulSoup(faq_page_response.text, "html.parser")
                faq_items = []
                for qa in faq_soup.find_all(["details", "div", "li"]):
                    question = qa.find([re.compile(r"h[1-6]"), "dt", "summary", "strong"])
                    answer = qa.find(["dd", "p", "div"])
                    if question and answer:
                        faq_items.append({"question": question.get_text(strip=True), "answer": answer.get_text(strip=True)})
                brand_insights["faqs"] = faq_items
            except requests.exceptions.RequestException as req_err:
                print(f"RequestException for {faq_page_url}: {req_err}") # Added logging
                brand_insights["faqs"] = [{"error": f"Link found but could not fetch content: {faq_page_url}"}]
        else:
            brand_insights["faqs"] = [{"error": "FAQs link not found"}]

        brand_insights["social_handles"] = extract_social_handles(soup)

        brand_insights["contact_details"] = extract_contact_details(soup)

        about_keywords = ["about", "about-us", "our-story"]
        about_link = find_policy_links(soup, about_keywords)
        if about_link:
            about_page_url = urljoin(website_url, about_link[list(about_link.keys())[0]])
            try:
                about_page_response = requests.get(about_page_url)
                about_page_response.raise_for_status()
                about_soup = BeautifulSoup(about_page_response.text, "html.parser")
                content = about_soup.find("div", class_="rte") or about_soup.find("article") or about_soup.find("body")
                if content:
                    brand_insights["about_brand"] = content.get_text(separator="\n", strip=True)
            except requests.exceptions.RequestException as req_err:
                print(f"RequestException for {about_page_url}: {req_err}") # Added logging
                brand_insights["about_brand"] = f"Link found but could not fetch content: {about_page_url}"
        else:
            brand_insights["about_brand"] = "Not found"

        important_link_keywords = {"track-order": "order_tracking", "contact": "contact_us", "blog": "blogs"}
        for keyword, insight_key in important_link_keywords.items():
            link_found = find_policy_links(soup, [keyword])
            if link_found:
                brand_insights["important_links"][insight_key] = urljoin(website_url, link_found[list(link_found.keys())[0]])
            else:
                brand_insights["important_links"][insight_key] = "Not found"

        return jsonify(brand_insights), 200

    except requests.exceptions.RequestException as e:
        print(f"Global RequestException: {e}") # Added logging
        if "404 Client Error" in str(e) or "Name or service not known" in str(e) or "Failed to establish a new connection" in str(e):
            return jsonify({"error": "Website not found or invalid Shopify URL"}), 401
        else:
            return jsonify({"error": f"Internal server error: {str(e)}"}), 500
    except Exception as e:
        print(f"Global Exception: {e}") # Added logging
        return jsonify({"error": f"An unexpected error occurred: {str(e)}"}), 500


