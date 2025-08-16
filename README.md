# Shopify Store Insights-Fetcher Application

This application is a Flask-based API that fetches various insights from a given Shopify store URL without using the official Shopify API. It is designed to be robust, scalable, and maintainable, adhering to best practices in software development.

## Features

- **Product Catalog**: Fetches the complete product catalog using the `/products.json` endpoint.
- **Hero Products**: (Placeholder) Identifies products likely displayed on the homepage.
- **Policy Documents**: Extracts content for Privacy Policy and Return/Refund policies.
- **FAQs**: Attempts to extract Frequently Asked Questions and their answers.
- **Social Handles**: Identifies links to the brand's social media profiles.
- **Contact Details**: Extracts email addresses and phone numbers.
- **About the Brand**: Attempts to extract information about the brand.
- **Important Links**: Identifies links for order tracking, contact us, and blogs.

## Technologies Used

- **Flask**: Web framework for building the API.
- **Requests**: For making HTTP requests to the Shopify store.
- **BeautifulSoup4**: For parsing HTML content and extracting data.
- **re (Regular Expressions)**: For pattern matching, especially for contact details.
- **urllib.parse.urljoin**: For robust URL handling.

## Setup and Installation

1.  **Clone the repository (or extract the provided archive):**

    ```bash
    git clone <repository_url>
    cd shopify_insights_fetcher
    ```

2.  **Create and activate a virtual environment:**

    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

    *(Note: `requirements.txt` will be generated based on installed packages.)*

## Running the Application

To start the Flask development server, run:

```bash
cd shopify_insights_fetcher
source venv/bin/activate
python src/main.py
```

The API will be accessible at `http://127.0.0.1:5000`.

## API Endpoint

### `GET /fetch_insights`

Fetches insights from a given Shopify store URL.

**Parameters:**

-   `website_url` (string, **required**): The URL of the Shopify store (e.g., `https://memy.co.in`).

**Example Request:**

```bash
curl "http://127.0.0.1:5000/fetch_insights?website_url=https://memy.co.in"
```

**Example Success Response (JSON):**

```json
{
  "about_brand": "...",
  "contact_details": {
    "emails": [...],
    "phone_numbers": [...]
  },
  "faqs": [...],
  "hero_products": [...],
  "important_links": {
    "blogs": "...",
    "contact_us": "...",
    "order_tracking": "..."
  },
  "privacy_policy": "...",
  "product_catalog": {
    "products": [...]
  },
  "return_refund_policies": "...",
  "social_handles": {
    "facebook": "...",
    "instagram": "..."
  }
}
```

**Error Responses:**

-   `400 Bad Request`: If `website_url` parameter is missing.
    ```json
    {
      "error": "website_url parameter is missing"
    }
    ```
-   `401 Unauthorized`: If the website is not found or is not a valid Shopify URL (or access is denied).
    ```json
    {
      "error": "Website not found or invalid Shopify URL"
    }
    ```
-   `500 Internal Server Error`: For any other internal server errors during the fetching process.
    ```json
    {
      "error": "Internal server error: <error_details>"
    }
    ```

## Running Tests

To run the unit tests for the application:

```bash
cd shopify_insights_fetcher
source venv/bin/activate
python -m unittest src/test_insights.py
```

## Design Considerations and Best Practices

-   **Modularity**: The application is structured with blueprints (`insights.py`) for better organization and separation of concerns.
-   **Error Handling**: Comprehensive error handling is implemented for missing parameters, website not found, and internal server errors.
-   **URL Handling**: `urllib.parse.urljoin` is used to correctly handle relative and absolute URLs when scraping.
-   **Robust Scraping**: `BeautifulSoup4` is used for parsing, with general selectors to maximize compatibility across different Shopify themes. Regular expressions are used for extracting contact details.
-   **Scalability**: The current implementation is suitable for single requests. For high-volume scraping, consider distributed scraping, caching, and rate limiting.
-   **Maintainability**: Code is kept clean with comments and adherence to Python best practices.

## Future Improvements (Bonus Section Considerations)

-   **Competitor Analysis**: Implement a module to find competitors and fetch insights for them. This could involve web search or more advanced techniques.
-   **Database Persistence**: Integrate a MySQL database to persist the fetched insights. This would involve defining models (e.g., using SQLAlchemy or an ORM) and updating the API to store and retrieve data.
-   **UI/Postman Collection**: Develop a simple UI or a Postman collection for easier demonstration and interaction with the API.
-   **Advanced Scraping**: Implement more sophisticated scraping logic for hero products, FAQs (especially for varied structures), and other dynamic content.
-   **LLM Integration**: Leverage LLMs to further structure and enrich disorganized data, as hinted in the assignment.



