"""
Test blog submission with image upload
"""
import requests
import os
from io import BytesIO
from PIL import Image

# Create a test image
def create_test_image():
    """Create a simple test image."""
    img = Image.new('RGB', (800, 600), color='blue')
    img_bytes = BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes

def test_blog_submission():
    """Test submitting a blog article with image."""
    print("\n" + "="*60)
    print("🧪 Testing Blog Submission with Image")
    print("="*60)
    
    # API endpoint
    api_url = "https://travel-load-enhance.preview.emergentagent.com/api/blog/submit"
    
    # Create test image
    print("\n📸 Creating test image...")
    test_image = create_test_image()
    
    # Prepare form data
    data = {
        'title': 'Test Article with Photo - Travel to Paris',
        'language': 'fr',
        'destination': 'Paris, France',
        'category': 'culture',
        'content': '''Ceci est un article de test pour vérifier que les photos sont bien uploadées sur Cloudinary et affichées correctement.

Paris est une ville magnifique avec de nombreux monuments historiques. La Tour Eiffel, le Louvre, Notre-Dame... 

Chaque coin de rue raconte une histoire. Les cafés parisiens sont emblématiques, et la gastronomie française est incomparable.

J'ai adoré me promener le long de la Seine au coucher du soleil. Les ponts sont magnifiquement éclairés et l'atmosphère est magique.

Le métro parisien est très pratique pour se déplacer rapidement dans la ville. Les stations sont bien indiquées et les rames passent fréquemment.

Je recommande vivement de visiter Montmartre et le Sacré-Cœur. La vue sur Paris depuis la basilique est époustouflante !

N'oubliez pas de goûter aux croissants et pains au chocolat dans une vraie boulangerie française. C'est un délice !

En conclusion, Paris mérite vraiment sa réputation de ville lumière. Une expérience inoubliable que je recommande à tous les voyageurs.''',
        'author_name': 'Test Bot',
        'author_email': 'test@example.com'
    }
    
    # Prepare files
    files = {
        'images': ('test_image.jpg', test_image, 'image/jpeg')
    }
    
    print("\n📤 Submitting article...")
    print(f"   Title: {data['title']}")
    print(f"   Destination: {data['destination']}")
    print(f"   Words: {len(data['content'].split())} words")
    print(f"   Image: 800x600 JPEG")
    
    try:
        response = requests.post(api_url, data=data, files=files, timeout=30)
        
        print(f"\n📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ Article submitted successfully!")
            print(f"   Article ID: {result.get('article_id', 'N/A')}")
            print(f"   Status: {result.get('status', 'N/A')}")
            print(f"   Moderation: {result.get('moderation_result', {})}")
            
            # Check if images were uploaded
            if 'image_urls' in result:
                print(f"\n📷 Images uploaded: {len(result['image_urls'])}")
                for idx, url in enumerate(result['image_urls'], 1):
                    print(f"   Image {idx}: {url[:80]}...")
            else:
                print("\n⚠️  No image_urls in response")
            
            return True
        else:
            print(f"\n❌ Submission failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_blog_submission()
    
    print("\n" + "="*60)
    if success:
        print("🎉 Test completed successfully!")
        print("\nNext steps:")
        print("1. Check https://travel-load-enhance.preview.emergentagent.com/blog")
        print("2. Verify images are displayed")
        print("3. Check email at feedback@traveltripntips.com if moderation")
    else:
        print("❌ Test failed - check logs above")
    print("="*60)
