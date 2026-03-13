# API Catalog Reference

Quick reference of popular APIs organized by category.

## Crypto & Finance

### CoinGecko (Free, No Auth)
- **Endpoint**: `https://api.coingecko.com/api/v3/coins/markets`
- **Use Case**: Crypto prices, market data
- **Auth**: None for basic tier
- **Rate Limit**: 10-30 calls/minute
- **Docs**: https://www.coingecko.com/en/api

### CoinMarketCap
- **Endpoint**: `https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest`
- **Use Case**: Market cap rankings, price data
- **Auth**: API Key
- **Rate Limit**: 10k calls/month (free)
- **Docs**: https://coinmarketcap.com/api/

### Alpha Vantage
- **Endpoint**: `https://www.alphavantage.co/query?function=TIME_SERIES_DAILY`
- **Use Case**: Stock prices, forex, crypto
- **Auth**: API Key
- **Rate Limit**: 25 calls/day (free)
- **Docs**: https://www.alphavantage.co/documentation/

## News & Content

### NewsAPI
- **Endpoint**: `https://newsapi.org/v2/everything`
- **Use Case**: News articles, headlines
- **Auth**: API Key
- **Rate Limit**: 100 requests/day (free)
- **Docs**: https://newsapi.org/docs

### GNews
- **Endpoint**: `https://gnews.io/api/v4/search`
- **Use Case**: News search, headlines
- **Auth**: API Key
- **Rate Limit**: 100 requests/day (free)
- **Docs**: https://gnews.io/docs/v4#introduction

## Weather

### OpenWeatherMap
- **Endpoint**: `https://api.openweathermap.org/data/2.5/weather`
- **Use Case**: Current weather, forecasts
- **Auth**: API Key
- **Rate Limit**: 1k calls/day (free)
- **Docs**: https://openweathermap.org/api

### WeatherAPI
- **Endpoint**: `https://api.weatherapi.com/v1/current.json`
- **Use Case**: Weather data, astronomy
- **Auth**: API Key
- **Rate Limit**: 1M calls/month (free)
- **Docs**: https://www.weatherapi.com/docs/

## AI & ML

### OpenAI API
- **Endpoint**: `https://api.openai.com/v1/chat/completions`
- **Use Case**: GPT models, embeddings
- **Auth**: API Key
- **Rate Limit**: Pay per use
- **Docs**: https://platform.openai.com/docs

### Anthropic Claude
- **Endpoint**: `https://api.anthropic.com/v1/messages`
- **Use Case**: Claude AI models
- **Auth**: API Key
- **Rate Limit**: Tier-based
- **Docs**: https://docs.anthropic.com/

### Hugging Face Inference
- **Endpoint**: `https://api-inference.huggingface.co/models/{model}`
- **Use Case**: Run open-source ML models
- **Auth**: API Key (free tier)
- **Rate Limit**: Variable by model
- **Docs**: https://huggingface.co/docs/api-inference/

## Search

### Brave Search API
- **Endpoint**: `https://api.search.brave.com/res/v1/web/search`
- **Use Case**: Privacy-focused web search
- **Auth**: API Key
- **Rate Limit**: 2k requests/month (free)
- **Docs**: https://api.search.brave.com/

### SerpAPI
- **Endpoint**: `https://serpapi.com/search`
- **Use Case**: Google search results
- **Auth**: API Key
- **Rate Limit**: 100 searches/month (free)
- **Docs**: https://serpapi.com/search-api

## Validation & Utilities

### AbstractAPI Email Validation
- **Endpoint**: `https://emailvalidation.abstractapi.com/v1/`
- **Use Case**: Email verification
- **Auth**: API Key
- **Rate Limit**: 100 requests/month (free)
- **Docs**: https://www.abstractapi.com/api/email-verification-validation-api

### Hunter.io
- **Endpoint**: `https://api.hunter.io/v2/email-verifier`
- **Use Case**: Email verification, finder
- **Auth**: API Key
- **Rate Limit**: 50 requests/month (free)
- **Docs**: https://hunter.io/api

## Geolocation

### IP Geolocation API (ipapi)
- **Endpoint**: `https://ipapi.co/{ip}/json/`
- **Use Case**: IP to location
- **Auth**: None (limited) / API Key
- **Rate Limit**: 30k/month (free with auth)
- **Docs**: https://ipapi.co/documentation/

### PositionStack
- **Endpoint**: `http://api.positionstack.com/v1/forward`
- **Use Case**: Geocoding, reverse geocoding
- **Auth**: API Key
- **Rate Limit**: 25k requests/month (free)
- **Docs**: https://positionstack.com/documentation

## Social Media

### Twitter/X API v2
- **Endpoint**: `https://api.twitter.com/2/tweets/search/recent`
- **Use Case**: Tweet search, user data
- **Auth**: OAuth 2.0 / Bearer Token
- **Rate Limit**: 100 requests/15min (basic)
- **Docs**: https://developer.twitter.com/en/docs/twitter-api

### Reddit API
- **Endpoint**: `https://oauth.reddit.com/r/{subreddit}/new`
- **Use Case**: Subreddit posts, comments
- **Auth**: OAuth 2.0
- **Rate Limit**: 60 requests/minute
- **Docs**: https://www.reddit.com/dev/api/

## Screenshots

### ScreenshotAPI.net
- **Endpoint**: `https://shot.screenshotapi.net/screenshot`
- **Use Case**: Website screenshots
- **Auth**: API Key
- **Rate Limit**: 100 screenshots/month (free)
- **Docs**: https://screenshotapi.net/documentation

### URL2PNG
- **Endpoint**: `https://api.url2png.com/v6/{apikey}/{token}/png/`
- **Use Case**: Website screenshots
- **Auth**: API Key
- **Rate Limit**: Paid only
- **Docs**: https://www.url2png.com/

## Image Generation

### Pollinations AI
- **Endpoint**: `https://image.pollinations.ai/prompt/{prompt}`
- **Use Case**: AI image generation
- **Auth**: None
- **Rate Limit**: Generous free tier
- **Docs**: https://pollinations.ai/

### Stability AI
- **Endpoint**: `https://api.stability.ai/v2beta/stable-image/generate/sd3`
- **Use Case**: Stable Diffusion images
- **Auth**: API Key
- **Rate Limit**: 25 credits (free trial)
- **Docs**: https://platform.stability.ai/

## Translation

### DeepL API
- **Endpoint**: `https://api-free.deepl.com/v2/translate`
- **Use Case**: High-quality translation
- **Auth**: API Key
- **Rate Limit**: 500k chars/month (free)
- **Docs**: https://www.deepl.com/docs-api

### LibreTranslate
- **Endpoint**: `https://libretranslate.com/translate`
- **Use Case**: Open-source translation
- **Auth**: None / API Key
- **Rate Limit**: Self-hostable
- **Docs**: https://libretranslate.com/docs/

## RSS & Web Scraping

### RSS2JSON
- **Endpoint**: `https://api.rss2json.com/v1/api.json`
- **Use Case**: Convert RSS to JSON
- **Auth**: API Key (free tier)
- **Rate Limit**: Variable
- **Docs**: https://rss2json.com/docs

### ScrapingBee
- **Endpoint**: `https://app.scrapingbee.com/api/v1/`
- **Use Case**: Web scraping proxy
- **Auth**: API Key
- **Rate Limit**: 200 credits (free trial)
- **Docs**: https://www.scrapingbee.com/documentation/

## Authentication Patterns

### API Key in Header
```
Authorization: Bearer YOUR_API_KEY
X-API-Key: YOUR_API_KEY
```

### API Key in Query
```
?api_key=YOUR_API_KEY
?key=YOUR_API_KEY
```

### OAuth 2.0
```
1. Get client ID and secret
2. Exchange for access token
3. Use token in Authorization header
```

## Common Response Patterns

### Success (200 OK)
```json
{
  "status": "success",
  "data": { ... }
}
```

### Rate Limited (429)
```json
{
  "error": "Rate limit exceeded",
  "retry_after": 60
}
```

### Authentication Failed (401)
```json
{
  "error": "Invalid API key"
}
```
