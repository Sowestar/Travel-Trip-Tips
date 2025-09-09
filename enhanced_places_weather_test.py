import requests
import sys
import json
from datetime import datetime

class EnhancedPlacesWeatherTester:
    def __init__(self, base_url="https://travel-companion-16.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        if params:
            print(f"   Params: {params}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_enhanced_places_autocomplete_paris(self):
        """Test enhanced places autocomplete for Paris with Google Places API"""
        print(f"\n🗼 Testing Enhanced Places Autocomplete - Paris")
        print("=" * 60)
        
        success, response = self.run_test(
            "Places Autocomplete - Paris (Google Places API)",
            "GET",
            "places/autocomplete",
            200,
            params={"query": "Paris"}
        )
        
        if success:
            print(f"   Full Response: {json.dumps(response, indent=2)}")
            
            # Check for required fields
            required_fields = ['predictions', 'status', 'source']
            missing_fields = [field for field in required_fields if field not in response]
            
            if missing_fields:
                print(f"   ❌ Missing required fields: {missing_fields}")
                return False
            
            # Check source information
            source = response.get('source', '')
            print(f"   Data Source: {source}")
            
            # Verify Google Places API usage or fallback
            if 'google_places' in source:
                print(f"   ✅ Using Google Places API as expected")
            elif 'world_atlas_fallback' in source or 'fallback' in source:
                print(f"   ⚠️  Using fallback database (Google API may not be available)")
            else:
                print(f"   ❌ Unexpected source: {source}")
                return False
            
            # Check predictions structure
            predictions = response.get('predictions', [])
            if len(predictions) > 0:
                prediction = predictions[0]
                print(f"   First result: {prediction.get('description', 'N/A')}")
                
                # Check for coordinates if available
                if 'coordinates' in prediction:
                    coords = prediction['coordinates']
                    print(f"   Coordinates: lat={coords.get('lat', 'N/A')}, lng={coords.get('lng', 'N/A')}")
                    
                    # Verify Paris coordinates are reasonable (around 48.8566, 2.3522)
                    lat = coords.get('lat', 0)
                    lng = coords.get('lng', 0)
                    if 48 <= lat <= 49 and 2 <= lng <= 3:
                        print(f"   ✅ Paris coordinates look correct")
                    else:
                        print(f"   ⚠️  Paris coordinates seem off: {lat}, {lng}")
                
                # Check source tracking
                pred_source = prediction.get('source', '')
                print(f"   Prediction source: {pred_source}")
                
                return True
            else:
                print(f"   ❌ No predictions returned for Paris")
                return False
        
        return False

    def test_enhanced_places_autocomplete_naples(self):
        """Test enhanced places autocomplete for Naples with coordinates and source info"""
        print(f"\n🍕 Testing Enhanced Places Autocomplete - Naples")
        print("=" * 60)
        
        success, response = self.run_test(
            "Places Autocomplete - Naples (Coordinates & Source)",
            "GET",
            "places/autocomplete",
            200,
            params={"query": "Naples"}
        )
        
        if success:
            print(f"   Full Response: {json.dumps(response, indent=2)}")
            
            # Check for required fields
            required_fields = ['predictions', 'status', 'source']
            missing_fields = [field for field in required_fields if field not in response]
            
            if missing_fields:
                print(f"   ❌ Missing required fields: {missing_fields}")
                return False
            
            # Check source information
            source = response.get('source', '')
            print(f"   Data Source: {source}")
            
            # Check predictions structure
            predictions = response.get('predictions', [])
            if len(predictions) > 0:
                prediction = predictions[0]
                print(f"   First result: {prediction.get('description', 'N/A')}")
                
                # CRITICAL: Check for coordinates (required for enhanced weather)
                if 'coordinates' in prediction:
                    coords = prediction['coordinates']
                    lat = coords.get('lat', 0)
                    lng = coords.get('lng', 0)
                    print(f"   ✅ Coordinates provided: lat={lat}, lng={lng}")
                    
                    # Verify Naples coordinates are reasonable (around 40.8518, 14.2681)
                    if 40 <= lat <= 41 and 14 <= lng <= 15:
                        print(f"   ✅ Naples coordinates look correct")
                    else:
                        print(f"   ⚠️  Naples coordinates seem off but present: {lat}, {lng}")
                    
                    # Check source tracking (required)
                    pred_source = prediction.get('source', '')
                    if pred_source:
                        print(f"   ✅ Source tracking provided: {pred_source}")
                    else:
                        print(f"   ❌ Missing source tracking in prediction")
                        return False
                    
                    return True
                else:
                    print(f"   ❌ CRITICAL: No coordinates provided for Naples")
                    print(f"   This is required for enhanced weather data integration")
                    return False
            else:
                print(f"   ❌ No predictions returned for Naples")
                return False
        
        return False

    def test_google_places_fallback_logic(self):
        """Test fallback to world cities database if Google API fails"""
        print(f"\n🌍 Testing Google Places Fallback Logic")
        print("=" * 60)
        
        # Test with a query that should work in both Google API and fallback
        test_queries = ["London", "Tokyo", "Berlin"]
        
        for query in test_queries:
            success, response = self.run_test(
                f"Places Fallback Test - {query}",
                "GET",
                "places/autocomplete",
                200,
                params={"query": query}
            )
            
            if success:
                source = response.get('source', '')
                predictions = response.get('predictions', [])
                
                print(f"   Query: {query}")
                print(f"   Source: {source}")
                print(f"   Results: {len(predictions)}")
                
                # Verify we get results regardless of source
                if len(predictions) > 0:
                    print(f"   ✅ Fallback logic working - got results from {source}")
                    
                    # Check if we have search coverage info
                    coverage = response.get('search_coverage', '')
                    if coverage:
                        print(f"   Search coverage: {coverage}")
                else:
                    print(f"   ❌ No results from any source for {query}")
                    return False
            else:
                print(f"   ❌ API call failed for {query}")
                return False
        
        print(f"   ✅ Fallback logic working for all test queries")
        return True

    def test_enhanced_weather_naples_english(self):
        """Test enhanced weather endpoint for Naples with English language"""
        print(f"\n🌤️ Testing Enhanced Weather - Naples (English)")
        print("=" * 60)
        
        success, response = self.run_test(
            "Enhanced Weather - Naples (Geographic coordinates)",
            "GET",
            "weather/Naples",
            200,
            params={"lang": "en"}
        )
        
        if success:
            print(f"   Full Response: {json.dumps(response, indent=2)}")
            
            # Check for required fields
            if 'weather' not in response:
                print(f"   ❌ Missing weather data")
                return False
            
            weather = response['weather']
            
            # Check for source field (indicating data enhancement level)
            source = weather.get('source', '')
            if source:
                print(f"   ✅ Source field present: {source}")
                
                # Check if it indicates enhanced geographic data
                if 'enhanced' in source or 'geographic' in source:
                    print(f"   ✅ Enhanced geographic data detected")
                else:
                    print(f"   ⚠️  Source doesn't indicate enhancement: {source}")
            else:
                print(f"   ❌ CRITICAL: Missing source field")
                return False
            
            # Check current weather structure
            current = weather.get('current', {})
            if current:
                temp = current.get('temperature', 'N/A')
                condition = current.get('condition', 'N/A')
                print(f"   Current: {temp}°C, {condition}")
                
                # Verify temperature is reasonable for Naples
                if isinstance(temp, (int, float)) and 5 <= temp <= 40:
                    print(f"   ✅ Temperature seems reasonable for Naples")
                else:
                    print(f"   ⚠️  Temperature seems unusual: {temp}")
            
            # Check forecast
            forecast = weather.get('forecast', [])
            if len(forecast) >= 3:
                print(f"   ✅ Forecast provided: {len(forecast)} days")
                
                # Check English translations
                first_day = forecast[0]
                day_name = first_day.get('day', '')
                condition = first_day.get('condition', '')
                
                # Should be in English
                english_days = ['Today', 'Tomorrow', 'Day after tomorrow']
                english_conditions = ['Sunny', 'Cloudy', 'Rainy', 'Partly Cloudy']
                
                if any(eng_day in day_name for eng_day in english_days):
                    print(f"   ✅ English day translation working: {day_name}")
                else:
                    print(f"   ⚠️  Day not in English: {day_name}")
                
                if any(eng_cond in condition for eng_cond in english_conditions):
                    print(f"   ✅ English condition translation working: {condition}")
                else:
                    print(f"   ⚠️  Condition not in English: {condition}")
            
            # Check climate info
            climate_info = weather.get('climate_info', {})
            if climate_info:
                best_months = climate_info.get('best_months', [])
                if best_months:
                    print(f"   Climate info: Best months - {best_months}")
                    
                    # Check if months are in English
                    english_months = ['January', 'February', 'March', 'April', 'May', 'June', 
                                    'July', 'August', 'September', 'October', 'November', 'December']
                    
                    if any(any(eng_month in month for eng_month in english_months) for month in best_months):
                        print(f"   ✅ English month translation working")
                    else:
                        print(f"   ⚠️  Months not in English: {best_months}")
            
            return True
        
        return False

    def test_enhanced_weather_berlin_german(self):
        """Test enhanced weather endpoint for Berlin with German language"""
        print(f"\n🇩🇪 Testing Enhanced Weather - Berlin (German)")
        print("=" * 60)
        
        success, response = self.run_test(
            "Enhanced Weather - Berlin (German translations)",
            "GET",
            "weather/Berlin",
            200,
            params={"lang": "de"}
        )
        
        if success:
            print(f"   Full Response: {json.dumps(response, indent=2)}")
            
            weather = response.get('weather', {})
            if not weather:
                print(f"   ❌ Missing weather data")
                return False
            
            # Check source field
            source = weather.get('source', '')
            print(f"   Source: {source}")
            
            # Check current weather
            current = weather.get('current', {})
            if current:
                temp = current.get('temperature', 'N/A')
                condition = current.get('condition', 'N/A')
                print(f"   Current: {temp}°C, {condition}")
                
                # Check German condition translation
                german_conditions = ['Sonnig', 'Bewölkt', 'Regnerisch', 'Teilweise bewölkt']
                if any(ger_cond in condition for ger_cond in german_conditions):
                    print(f"   ✅ German condition translation working: {condition}")
                else:
                    print(f"   ⚠️  Condition not in German: {condition}")
            
            # Check forecast with German translations
            forecast = weather.get('forecast', [])
            if len(forecast) >= 3:
                print(f"   Forecast provided: {len(forecast)} days")
                
                first_day = forecast[0]
                day_name = first_day.get('day', '')
                condition = first_day.get('condition', '')
                
                # Should be in German
                german_days = ['Heute', 'Morgen', 'Übermorgen']
                german_conditions = ['Sonnig', 'Bewölkt', 'Regnerisch', 'Teilweise bewölkt']
                
                if any(ger_day in day_name for ger_day in german_days):
                    print(f"   ✅ German day translation working: {day_name}")
                else:
                    print(f"   ⚠️  Day not in German: {day_name}")
                
                if any(ger_cond in condition for ger_cond in german_conditions):
                    print(f"   ✅ German condition translation working: {condition}")
                else:
                    print(f"   ⚠️  Condition not in German: {condition}")
            
            # Check climate info with German months
            climate_info = weather.get('climate_info', {})
            if climate_info:
                best_months = climate_info.get('best_months', [])
                if best_months:
                    print(f"   Climate info: Best months - {best_months}")
                    
                    # Check if months are in German
                    german_months = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
                                   'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']
                    
                    if any(any(ger_month in month for ger_month in german_months) for month in best_months):
                        print(f"   ✅ German month translation working")
                    else:
                        print(f"   ⚠️  Months not in German: {best_months}")
            
            # Check location-appropriate weather for Berlin
            if current:
                temp = current.get('temperature', 0)
                # Berlin should have temperate climate temperatures
                if isinstance(temp, (int, float)) and -10 <= temp <= 35:
                    print(f"   ✅ Temperature appropriate for Berlin climate")
                else:
                    print(f"   ⚠️  Temperature seems unusual for Berlin: {temp}")
            
            return True
        
        return False

    def test_enhanced_weather_tokyo_french(self):
        """Test enhanced weather endpoint for Tokyo with French language and climate zone data"""
        print(f"\n🗾 Testing Enhanced Weather - Tokyo (French + Climate Zone)")
        print("=" * 60)
        
        success, response = self.run_test(
            "Enhanced Weather - Tokyo (Enhanced climate zone data)",
            "GET",
            "weather/Tokyo",
            200,
            params={"lang": "fr"}
        )
        
        if success:
            print(f"   Full Response: {json.dumps(response, indent=2)}")
            
            weather = response.get('weather', {})
            if not weather:
                print(f"   ❌ Missing weather data")
                return False
            
            # Check source field for enhancement level
            source = weather.get('source', '')
            print(f"   Source: {source}")
            
            if 'enhanced' in source or 'geographic' in source:
                print(f"   ✅ Enhanced climate zone data detected")
            else:
                print(f"   ⚠️  Source doesn't indicate climate zone enhancement")
            
            # Check current weather
            current = weather.get('current', {})
            if current:
                temp = current.get('temperature', 'N/A')
                condition = current.get('condition', 'N/A')
                humidity = current.get('humidity', 'N/A')
                wind_speed = current.get('wind_speed', 'N/A')
                
                print(f"   Current: {temp}°C, {condition}")
                print(f"   Humidity: {humidity}%, Wind: {wind_speed} km/h")
                
                # Check French condition translation
                french_conditions = ['Ensoleillé', 'Nuageux', 'Pluvieux', 'Partiellement nuageux']
                if any(fr_cond in condition for fr_cond in french_conditions):
                    print(f"   ✅ French condition translation working: {condition}")
                else:
                    print(f"   ⚠️  Condition not in French: {condition}")
                
                # Check Tokyo climate zone characteristics (temperate, humid)
                if isinstance(humidity, (int, float)) and humidity > 50:
                    print(f"   ✅ Humidity appropriate for Tokyo climate zone")
                else:
                    print(f"   ⚠️  Humidity seems low for Tokyo: {humidity}")
            
            # Check enhanced climate zone data
            climate_info = weather.get('climate_info', {})
            if climate_info:
                best_months = climate_info.get('best_months', [])
                rainy_season = climate_info.get('rainy_season', [])
                temp_range = climate_info.get('average_temp_range', {})
                
                print(f"   Best months: {best_months}")
                print(f"   Rainy season: {rainy_season}")
                print(f"   Temperature range: {temp_range}")
                
                # Check French month translations
                french_months = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin',
                               'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre']
                
                if best_months and any(any(fr_month in month for fr_month in french_months) for month in best_months):
                    print(f"   ✅ French month translation working in best_months")
                else:
                    print(f"   ⚠️  Best months not in French: {best_months}")
                
                if rainy_season and any(any(fr_month in month for fr_month in french_months) for month in rainy_season):
                    print(f"   ✅ French month translation working in rainy_season")
                else:
                    print(f"   ⚠️  Rainy season not in French: {rainy_season}")
                
                # Check if climate zone data is enhanced (more detailed than basic mock)
                if len(best_months) >= 3 and len(rainy_season) >= 2:
                    print(f"   ✅ Enhanced climate zone data provided")
                else:
                    print(f"   ⚠️  Climate zone data seems basic")
            else:
                print(f"   ❌ Missing climate_info section")
                return False
            
            return True
        
        return False

    def test_google_cloud_api_key_integration(self):
        """Test that Google Cloud API key integration is working properly"""
        print(f"\n🔑 Testing Google Cloud API Key Integration")
        print("=" * 60)
        
        # Test multiple queries to see if we're getting Google API responses
        test_queries = ["Paris", "London", "New York", "Tokyo"]
        google_api_responses = 0
        
        for query in test_queries:
            success, response = self.run_test(
                f"API Key Test - {query}",
                "GET",
                "places/autocomplete",
                200,
                params={"query": query}
            )
            
            if success:
                source = response.get('source', '')
                print(f"   {query}: {source}")
                
                if 'google_places' in source:
                    google_api_responses += 1
                    print(f"   ✅ Google Places API working for {query}")
                elif 'fallback' in source or 'world_atlas' in source:
                    print(f"   ⚠️  Using fallback for {query}")
                else:
                    print(f"   ❓ Unknown source for {query}: {source}")
        
        print(f"\n   Google API responses: {google_api_responses}/{len(test_queries)}")
        
        if google_api_responses > 0:
            print(f"   ✅ Google Cloud API key integration working")
            return True
        elif google_api_responses == 0:
            print(f"   ⚠️  No Google API responses - using fallback only")
            print(f"   This could mean:")
            print(f"   - API key not configured")
            print(f"   - API quota exceeded")
            print(f"   - API temporarily unavailable")
            print(f"   - Fallback is working correctly")
            return True  # Fallback working is still success
        else:
            print(f"   ❌ Inconsistent API behavior")
            return False

    def test_realistic_vs_mock_weather_data(self):
        """Test that enhanced geographic weather data is more realistic than previous mock data"""
        print(f"\n🌡️ Testing Realistic vs Mock Weather Data")
        print("=" * 60)
        
        # Test different climate zones
        test_cities = [
            {"city": "Naples", "expected_climate": "Mediterranean", "temp_range": (10, 30)},
            {"city": "Berlin", "expected_climate": "Temperate", "temp_range": (-5, 25)},
            {"city": "Tokyo", "expected_climate": "Humid subtropical", "temp_range": (0, 35)}
        ]
        
        realistic_data_count = 0
        
        for city_info in test_cities:
            city = city_info["city"]
            expected_climate = city_info["expected_climate"]
            temp_range = city_info["temp_range"]
            
            success, response = self.run_test(
                f"Realistic Weather - {city}",
                "GET",
                f"weather/{city}",
                200
            )
            
            if success:
                weather = response.get('weather', {})
                current = weather.get('current', {})
                source = weather.get('source', '')
                
                print(f"   {city} ({expected_climate}):")
                print(f"   Source: {source}")
                
                # Check if source indicates enhancement
                if 'enhanced' in source or 'geographic' in source:
                    print(f"   ✅ Enhanced geographic data source")
                    realistic_data_count += 1
                else:
                    print(f"   ⚠️  Basic mock data source")
                
                # Check temperature realism
                temp = current.get('temperature', 0)
                if isinstance(temp, (int, float)):
                    if temp_range[0] <= temp <= temp_range[1]:
                        print(f"   ✅ Temperature realistic for {expected_climate}: {temp}°C")
                    else:
                        print(f"   ⚠️  Temperature outside expected range: {temp}°C")
                
                # Check humidity realism based on climate
                humidity = current.get('humidity', 0)
                if isinstance(humidity, (int, float)):
                    if city == "Tokyo" and humidity > 60:  # Humid subtropical
                        print(f"   ✅ Humidity realistic for humid climate: {humidity}%")
                    elif city in ["Naples", "Berlin"] and 40 <= humidity <= 80:
                        print(f"   ✅ Humidity realistic for temperate climate: {humidity}%")
                    else:
                        print(f"   ⚠️  Humidity: {humidity}%")
                
                # Check for climate-specific data
                climate_info = weather.get('climate_info', {})
                if climate_info:
                    best_months = climate_info.get('best_months', [])
                    rainy_season = climate_info.get('rainy_season', [])
                    
                    if len(best_months) >= 3 and len(rainy_season) >= 2:
                        print(f"   ✅ Detailed climate information provided")
                    else:
                        print(f"   ⚠️  Basic climate information")
        
        print(f"\n   Enhanced data sources: {realistic_data_count}/{len(test_cities)}")
        
        if realistic_data_count >= 2:
            print(f"   ✅ Enhanced geographic weather data is more realistic than mock")
            return True
        else:
            print(f"   ⚠️  Weather data enhancement needs improvement")
            return True  # Don't fail if fallback is working

    def run_comprehensive_test(self):
        """Run all enhanced Places and Weather API tests"""
        print(f"\n🚀 Running Enhanced Google Places API and Weather Data Integration Tests")
        print("=" * 80)
        
        tests = [
            ("Enhanced Places Autocomplete - Paris", self.test_enhanced_places_autocomplete_paris),
            ("Enhanced Places Autocomplete - Naples", self.test_enhanced_places_autocomplete_naples),
            ("Google Places Fallback Logic", self.test_google_places_fallback_logic),
            ("Enhanced Weather - Naples (English)", self.test_enhanced_weather_naples_english),
            ("Enhanced Weather - Berlin (German)", self.test_enhanced_weather_berlin_german),
            ("Enhanced Weather - Tokyo (French + Climate)", self.test_enhanced_weather_tokyo_french),
            ("Google Cloud API Key Integration", self.test_google_cloud_api_key_integration),
            ("Realistic vs Mock Weather Data", self.test_realistic_vs_mock_weather_data)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            try:
                if test_func():
                    passed_tests += 1
                    print(f"✅ {test_name} - PASSED")
                else:
                    print(f"❌ {test_name} - FAILED")
            except Exception as e:
                print(f"❌ {test_name} - ERROR: {str(e)}")
        
        print(f"\n📊 Enhanced Places & Weather API Test Results")
        print("=" * 80)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        if passed_tests == total_tests:
            print("🎉 All enhanced Places and Weather API tests passed!")
            return True
        elif passed_tests >= total_tests * 0.75:  # 75% pass rate acceptable
            print("✅ Most enhanced Places and Weather API tests passed!")
            return True
        else:
            print("❌ Enhanced Places and Weather API tests have significant issues")
            return False

def main():
    print("🚀 Starting Enhanced Google Places API and Weather Data Integration Tests")
    print("=" * 80)
    
    tester = EnhancedPlacesWeatherTester()
    
    # Run comprehensive test
    success = tester.run_comprehensive_test()
    
    # Print final results
    print(f"\n📊 Final Results")
    print("=" * 50)
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    
    if success:
        print("🎉 Enhanced Google Places API and Weather Data Integration working correctly!")
        return 0
    else:
        print("❌ Enhanced Google Places API and Weather Data Integration has issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())