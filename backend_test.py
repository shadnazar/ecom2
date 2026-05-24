"""
Backend API Testing for Celesta Glow - New Endpoints
Tests 8 new backend endpoints added to the ecommerce app
"""
import requests
import json
import sys
from datetime import datetime

# Base URL from frontend/.env
BASE_URL = "https://shop-staging-8.preview.emergentagent.com/api"

# Admin credentials
ADMIN_PASSWORD = "celestaglow2024"

# Test results tracking
test_results = []

def log_test(name, passed, details=""):
    """Log test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    test_results.append({"name": name, "passed": passed, "details": details})
    print(f"{status} - {name}")
    if details:
        print(f"  Details: {details}")

def get_admin_token():
    """Login as admin and get session token"""
    try:
        response = requests.post(
            f"{BASE_URL}/admin/login",
            json={"password": ADMIN_PASSWORD},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("token")
        else:
            print(f"❌ Admin login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Admin login error: {e}")
        return None

def test_1_cart_validate_with_shade():
    """Test 1: POST /api/cart/validate with shade_id"""
    print("\n=== Test 1: Cart Validation with Shade ID ===")
    
    # First, get a product to test with
    try:
        # Get products list
        products_resp = requests.get(f"{BASE_URL}/products", timeout=10)
        if products_resp.status_code != 200:
            log_test("Test 1: Cart validate with shade_id", False, f"Failed to fetch products: {products_resp.status_code}")
            return
        
        products = products_resp.json()
        if isinstance(products, dict):
            products = products.get("items", [])
        
        # Find a product (preferably cosmetics with shades, but any will do)
        test_product = None
        for p in products:
            if p.get("is_active"):
                test_product = p
                break
        
        if not test_product:
            log_test("Test 1: Cart validate with shade_id", False, "No active products found")
            return
        
        # Test with shade_id (even if product doesn't have shades, API should handle gracefully)
        payload = {
            "items": [
                {
                    "product_slug": test_product.get("slug"),
                    "quantity": 1,
                    "shade_id": "nude-rose"
                }
            ],
            "payment_method": "prepaid"
        }
        
        response = requests.post(
            f"{BASE_URL}/cart/validate",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            # Check response structure
            has_items = "items" in data
            has_stock_warnings = "stock_warnings" in data
            
            # Check if items have shade fields when applicable
            items = data.get("items", [])
            details = f"Response includes items: {has_items}, stock_warnings: {has_stock_warnings}, item_count: {len(items)}"
            
            # If product has shades and we sent shade_id, check if shade fields are present
            if items:
                first_item = items[0]
                has_shade_fields = "shade_id" in first_item or "shade_name" in first_item or "shade_hex" in first_item
                details += f", has_shade_fields: {has_shade_fields}"
            
            log_test("Test 1: Cart validate with shade_id", True, details)
        else:
            log_test("Test 1: Cart validate with shade_id", False, f"Status {response.status_code}: {response.text[:200]}")
    
    except Exception as e:
        log_test("Test 1: Cart validate with shade_id", False, f"Exception: {str(e)}")

def test_2_admin_orders_with_filters(admin_token):
    """Test 2: GET /api/admin/orders with filters"""
    print("\n=== Test 2: Admin Orders with Filters ===")
    
    if not admin_token:
        log_test("Test 2: Admin orders with filters", False, "No admin token")
        return
    
    try:
        # Test with date filters
        params = {
            "date_from": "2025-01-01",
            "date_to": "2026-12-31"
        }
        
        response = requests.get(
            f"{BASE_URL}/admin/orders",
            params=params,
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            is_list = isinstance(data, list)
            count = len(data) if is_list else 0
            log_test("Test 2: Admin orders with filters", True, f"Returned {count} orders (list: {is_list})")
        else:
            log_test("Test 2: Admin orders with filters", False, f"Status {response.status_code}: {response.text[:200]}")
    
    except Exception as e:
        log_test("Test 2: Admin orders with filters", False, f"Exception: {str(e)}")

def test_3_admin_orders_export_csv(admin_token):
    """Test 3: GET /api/admin/orders/export?fmt=csv"""
    print("\n=== Test 3: Admin Orders Export CSV ===")
    
    if not admin_token:
        log_test("Test 3: Admin orders export CSV", False, "No admin token")
        return
    
    try:
        response = requests.get(
            f"{BASE_URL}/admin/orders/export",
            params={"fmt": "csv"},
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if response.status_code == 200:
            content_type = response.headers.get("content-type", "")
            is_csv = "text/csv" in content_type
            has_content = len(response.content) > 0
            
            # Check for expected headers in CSV
            content_text = response.text
            has_headers = "Order ID" in content_text and "Customer Name" in content_text and "AWB Number" in content_text
            
            details = f"Content-Type: {content_type}, has_content: {has_content}, has_headers: {has_headers}"
            log_test("Test 3: Admin orders export CSV", is_csv and has_content and has_headers, details)
        else:
            log_test("Test 3: Admin orders export CSV", False, f"Status {response.status_code}: {response.text[:200]}")
    
    except Exception as e:
        log_test("Test 3: Admin orders export CSV", False, f"Exception: {str(e)}")

def test_4_admin_orders_export_xlsx(admin_token):
    """Test 4: GET /api/admin/orders/export?fmt=xlsx"""
    print("\n=== Test 4: Admin Orders Export XLSX ===")
    
    if not admin_token:
        log_test("Test 4: Admin orders export XLSX", False, "No admin token")
        return
    
    try:
        response = requests.get(
            f"{BASE_URL}/admin/orders/export",
            params={"fmt": "xlsx"},
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if response.status_code == 200:
            content_type = response.headers.get("content-type", "")
            is_xlsx = "spreadsheetml.sheet" in content_type or "application/vnd.openxmlformats" in content_type
            has_content = len(response.content) > 0
            
            details = f"Content-Type: {content_type}, has_content: {has_content}, size: {len(response.content)} bytes"
            log_test("Test 4: Admin orders export XLSX", is_xlsx and has_content, details)
        else:
            log_test("Test 4: Admin orders export XLSX", False, f"Status {response.status_code}: {response.text[:200]}")
    
    except Exception as e:
        log_test("Test 4: Admin orders export XLSX", False, f"Exception: {str(e)}")

def test_5_admin_orders_daily_summary(admin_token):
    """Test 5: GET /api/admin/orders/daily-summary?days=30"""
    print("\n=== Test 5: Admin Orders Daily Summary ===")
    
    if not admin_token:
        log_test("Test 5: Admin orders daily summary", False, "No admin token")
        return
    
    try:
        response = requests.get(
            f"{BASE_URL}/admin/orders/daily-summary",
            params={"days": 30},
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            has_days = "days" in data
            has_total_orders = "total_orders" in data
            has_total_revenue = "total_revenue" in data
            
            days_list = data.get("days", [])
            days_count = len(days_list)
            
            # Check structure of days array
            valid_structure = False
            if days_list and len(days_list) > 0:
                first_day = days_list[0]
                valid_structure = all(k in first_day for k in ["date", "orders", "revenue", "cod_orders", "cod_pct", "items_sold"])
            
            details = f"has_days: {has_days}, days_count: {days_count}, has_total_orders: {has_total_orders}, has_total_revenue: {has_total_revenue}, valid_structure: {valid_structure}"
            
            passed = has_days and has_total_orders and has_total_revenue and days_count == 30 and valid_structure
            log_test("Test 5: Admin orders daily summary", passed, details)
        else:
            log_test("Test 5: Admin orders daily summary", False, f"Status {response.status_code}: {response.text[:200]}")
    
    except Exception as e:
        log_test("Test 5: Admin orders daily summary", False, f"Exception: {str(e)}")

def test_6_admin_products_with_shades(admin_token):
    """Test 6: POST /api/admin/products with shades field"""
    print("\n=== Test 6: Admin Create Product with Shades ===")
    
    if not admin_token:
        log_test("Test 6: Admin create product with shades", False, "No admin token")
        return
    
    test_slug = f"test-lipstick-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    try:
        # Create product with shades
        payload = {
            "slug": test_slug,
            "name": "Test Lipstick",
            "short_name": "Test Lipstick",
            "category": "cosmetics",
            "niche": "cosmetics",
            "mrp": 599,
            "prepaid_price": 399,
            "cod_price": 449,
            "shades": [
                {
                    "id": "nude",
                    "name": "Nude",
                    "hex": "#d8a584",
                    "stock_qty": 50
                },
                {
                    "id": "berry",
                    "name": "Berry",
                    "hex": "#9d2356",
                    "stock_qty": 30
                }
            ]
        }
        
        response = requests.post(
            f"{BASE_URL}/admin/products",
            json=payload,
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if response.status_code == 200:
            # Now fetch the product to verify shades were saved
            get_response = requests.get(
                f"{BASE_URL}/products/{test_slug}",
                timeout=10
            )
            
            if get_response.status_code == 200:
                product = get_response.json()
                shades = product.get("shades", [])
                has_shades = len(shades) == 2
                
                # Verify shade structure
                valid_shades = False
                if shades:
                    first_shade = shades[0]
                    valid_shades = all(k in first_shade for k in ["id", "name", "hex", "stock_qty"])
                
                details = f"Product created, shades_count: {len(shades)}, has_shades: {has_shades}, valid_structure: {valid_shades}"
                
                # Clean up - delete test product
                delete_response = requests.delete(
                    f"{BASE_URL}/admin/products/{test_slug}",
                    headers={"X-Admin-Token": admin_token},
                    timeout=10
                )
                details += f", cleanup: {delete_response.status_code == 200}"
                
                log_test("Test 6: Admin create product with shades", has_shades and valid_shades, details)
            else:
                log_test("Test 6: Admin create product with shades", False, f"Failed to fetch created product: {get_response.status_code}")
        else:
            log_test("Test 6: Admin create product with shades", False, f"Status {response.status_code}: {response.text[:200]}")
    
    except Exception as e:
        log_test("Test 6: Admin create product with shades", False, f"Exception: {str(e)}")

def test_7_admin_review_moderation(admin_token):
    """Test 7: PATCH /api/admin/reviews/{review_id}"""
    print("\n=== Test 7: Admin Review Moderation ===")
    
    if not admin_token:
        log_test("Test 7: Admin review moderation", False, "No admin token")
        return
    
    try:
        # First, get existing reviews
        get_response = requests.get(
            f"{BASE_URL}/admin/reviews",
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if get_response.status_code != 200:
            log_test("Test 7: Admin review moderation", False, f"Failed to fetch reviews: {get_response.status_code}")
            return
        
        reviews = get_response.json()
        if not reviews or len(reviews) == 0:
            log_test("Test 7: Admin review moderation", False, "No reviews found to test moderation")
            return
        
        review_id = reviews[0].get("id")
        
        # Test 1: Approve and feature the review
        patch_response = requests.patch(
            f"{BASE_URL}/admin/reviews/{review_id}",
            json={
                "status": "approved",
                "featured": True,
                "reply": "Thank you for your feedback!"
            },
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if patch_response.status_code != 200:
            log_test("Test 7: Admin review moderation", False, f"PATCH failed: {patch_response.status_code} - {patch_response.text[:200]}")
            return
        
        patch_data = patch_response.json()
        first_patch_success = patch_data.get("success") and patch_data.get("modified", 0) > 0
        
        # Test 2: Reject the review
        patch_response2 = requests.patch(
            f"{BASE_URL}/admin/reviews/{review_id}",
            json={"status": "rejected"},
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if patch_response2.status_code != 200:
            log_test("Test 7: Admin review moderation", False, f"Second PATCH failed: {patch_response2.status_code}")
            return
        
        # Verify rejected review doesn't appear in public endpoint
        public_response = requests.get(f"{BASE_URL}/reviews", timeout=10)
        if public_response.status_code == 200:
            public_reviews = public_response.json()
            rejected_in_public = any(r.get("id") == review_id for r in public_reviews)
            
            details = f"First PATCH success: {first_patch_success}, rejected_in_public: {rejected_in_public}"
            log_test("Test 7: Admin review moderation", first_patch_success and not rejected_in_public, details)
        else:
            log_test("Test 7: Admin review moderation", False, f"Failed to verify public reviews: {public_response.status_code}")
    
    except Exception as e:
        log_test("Test 7: Admin review moderation", False, f"Exception: {str(e)}")

def test_8_admin_reviews_bulk_status(admin_token):
    """Test 8: POST /api/admin/reviews/bulk-status"""
    print("\n=== Test 8: Admin Reviews Bulk Status ===")
    
    if not admin_token:
        log_test("Test 8: Admin reviews bulk status", False, "No admin token")
        return
    
    try:
        # Get reviews to test with
        get_response = requests.get(
            f"{BASE_URL}/admin/reviews",
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if get_response.status_code != 200:
            log_test("Test 8: Admin reviews bulk status", False, f"Failed to fetch reviews: {get_response.status_code}")
            return
        
        reviews = get_response.json()
        if not reviews or len(reviews) == 0:
            log_test("Test 8: Admin reviews bulk status", False, "No reviews found")
            return
        
        # Take first review ID
        review_ids = [reviews[0].get("id")]
        
        # Bulk approve
        response = requests.post(
            f"{BASE_URL}/admin/reviews/bulk-status",
            json={
                "ids": review_ids,
                "status": "approved"
            },
            headers={"X-Admin-Token": admin_token},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            success = data.get("success")
            modified = data.get("modified", 0)
            
            details = f"success: {success}, modified: {modified}"
            log_test("Test 8: Admin reviews bulk status", success and modified > 0, details)
        else:
            log_test("Test 8: Admin reviews bulk status", False, f"Status {response.status_code}: {response.text[:200]}")
    
    except Exception as e:
        log_test("Test 8: Admin reviews bulk status", False, f"Exception: {str(e)}")

def test_9_order_creation_with_shade(admin_token):
    """Test 9: POST /api/orders with shade_id"""
    print("\n=== Test 9: Order Creation with Shade ID ===")
    
    try:
        # Get a product to order
        products_resp = requests.get(f"{BASE_URL}/products", timeout=10)
        if products_resp.status_code != 200:
            log_test("Test 9: Order creation with shade_id", False, f"Failed to fetch products: {products_resp.status_code}")
            return
        
        products = products_resp.json()
        if isinstance(products, dict):
            products = products.get("items", [])
        
        # Find an active product
        test_product = None
        for p in products:
            if p.get("is_active") and not p.get("is_to_be_launched"):
                test_product = p
                break
        
        if not test_product:
            log_test("Test 9: Order creation with shade_id", False, "No active products found")
            return
        
        # Create order with shade_id
        payload = {
            "name": "Priya Sharma",
            "phone": "9876543210",
            "email": "priya.test@example.com",
            "house_number": "123",
            "area": "MG Road",
            "pincode": "110001",
            "state": "Delhi",
            "payment_method": "COD",
            "amount": test_product.get("cod_price", 599),
            "items": [
                {
                    "slug": test_product.get("slug"),
                    "name": test_product.get("name"),
                    "quantity": 1,
                    "price": test_product.get("cod_price", 599),
                    "shade_id": "nude-rose"
                }
            ]
        }
        
        response = requests.post(
            f"{BASE_URL}/orders",
            json=payload,
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            has_order_id = "order_id" in data
            order_id = data.get("order_id", "")
            
            details = f"Order created: {has_order_id}, order_id: {order_id}"
            log_test("Test 9: Order creation with shade_id", has_order_id, details)
        else:
            log_test("Test 9: Order creation with shade_id", False, f"Status {response.status_code}: {response.text[:300]}")
    
    except Exception as e:
        log_test("Test 9: Order creation with shade_id", False, f"Exception: {str(e)}")

def print_summary():
    """Print test summary"""
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for t in test_results if t["passed"])
    failed = sum(1 for t in test_results if not t["passed"])
    total = len(test_results)
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed} ✅")
    print(f"Failed: {failed} ❌")
    
    if failed > 0:
        print("\n--- FAILED TESTS ---")
        for t in test_results:
            if not t["passed"]:
                print(f"❌ {t['name']}")
                if t["details"]:
                    print(f"   {t['details']}")
    
    print("\n" + "="*60)

def main():
    print("="*60)
    print("CELESTA GLOW - NEW BACKEND ENDPOINTS TEST")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    print(f"Testing 8 new endpoints")
    print("="*60)
    
    # Get admin token
    print("\n🔐 Logging in as admin...")
    admin_token = get_admin_token()
    
    if not admin_token:
        print("❌ Failed to get admin token. Cannot proceed with admin tests.")
        print("Continuing with public endpoint tests...")
    else:
        print(f"✅ Admin token obtained")
    
    # Run all tests
    test_1_cart_validate_with_shade()
    test_2_admin_orders_with_filters(admin_token)
    test_3_admin_orders_export_csv(admin_token)
    test_4_admin_orders_export_xlsx(admin_token)
    test_5_admin_orders_daily_summary(admin_token)
    test_6_admin_products_with_shades(admin_token)
    test_7_admin_review_moderation(admin_token)
    test_8_admin_reviews_bulk_status(admin_token)
    test_9_order_creation_with_shade(admin_token)
    
    # Print summary
    print_summary()
    
    # Exit with appropriate code
    failed_count = sum(1 for t in test_results if not t["passed"])
    sys.exit(0 if failed_count == 0 else 1)

if __name__ == "__main__":
    main()
