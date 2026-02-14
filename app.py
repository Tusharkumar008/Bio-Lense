from flask import Flask, request, jsonify, render_template,session, redirect , url_for, flash,abort
from disease_detection import predict_disease, get_recommendations
from auth import auth_bp, init_app, login_required, get_mysql
import os
from admin import admin_bp
from dotenv import load_dotenv

import google.generativeai as genai
import json


from werkzeug.utils import secure_filename
import time
UPLOAD_FOLDER_FORUM = 'static/uploads/forum_images'
os.makedirs(UPLOAD_FOLDER_FORUM, exist_ok=True)





load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')
init_app(app)
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)


@app.route('/')
def home():
    user_name = session.get('user_name')  # Get the user_name from the session if it exists
    return render_template('index.html', user_name=user_name)

@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    if 'image' not in request.files:
        return jsonify({'status': 'error', 'error': 'No image provided'})

    file = request.files['image']
    if file.filename == '':
        return jsonify({'status': 'error', 'error': 'No image selected'})

    try:
        # Process image and get prediction from your model
        img_bytes = file.read()
        predicted_class, confidence = predict_disease(img_bytes)

        # Generate comprehensive Gemini AI content for all aspects
        gemini_content = generate_complete_gemini_analysis(predicted_class, confidence)

        # Return all the Gemini-generated content
        response_data = {
            'status': 'success',
            'prediction': predicted_class,
            'confidence': confidence,
            'detailed_info': gemini_content.get('disease_explanation', ''),
            'recommendations': gemini_content.get('treatment_recommendations', []),
            'symptoms': gemini_content.get('symptoms', []),
            'prevention_tips': gemini_content.get('prevention_tips', []),
            'care_instructions': gemini_content.get('care_instructions', '')
        }

        return jsonify(response_data)

    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)})

def generate_complete_gemini_analysis(disease_name, confidence):
    """Generate comprehensive plant disease information using Gemini AI"""
    
    # Format the disease name for better readability
    formatted_disease = disease_name.replace('_', ' ').replace('___', ' - ')
    
    # Prepare a comprehensive prompt for Gemini
    prompt = f"""
    As a plant disease expert, I need comprehensive information about the plant disease "{formatted_disease}" 
    which has been detected with {confidence*100:.1f}% confidence.
    
    Please provide:
    1. A detailed explanation of this plant disease including its causes and typical progression
    2. A list of 5-7 specific symptoms that help identify this disease
    3. 4-6 specific treatment recommendations
    4. 3-5 prevention tips to avoid this disease in the future
    5. General care instructions for a plant affected by this disease
    
    Format your response as JSON with the following structure:
    {{
        "disease_explanation": "detailed paragraph explanation here",
        "symptoms": ["symptom1", "symptom2", "symptom3", "symptom4", "symptom5"],
        "treatment_recommendations": ["rec1", "rec2", "rec3", "rec4"],
        "prevention_tips": ["tip1", "tip2", "tip3"],
        "care_instructions": "paragraph with care instructions"
    }}
    
    Only respond with valid JSON. Make sure all content is accurate, practical, and helpful for gardeners.
    """
    
    try:
        # Create Gemini model
        model = genai.GenerativeModel('gemini-1.5-pro')
        
        # Generate content
        response = model.generate_content(prompt)
        
        # Parse the JSON response
        try:
            # Extract JSON from response text
            response_text = response.text
            # Look for JSON content (handling potential formatting)
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                gemini_response = json.loads(json_str)
                return gemini_response
            else:
                raise ValueError("No JSON found in response")
        
        except (json.JSONDecodeError, ValueError) as e:
            print(f"JSON parsing error: {e}")
            print(f"Raw response: {response.text}")
            # Fall back to default recommendations
            raise ValueError("Failed to parse Gemini response as JSON")
            
    except Exception as e:
        print(f"Gemini API Error: {e}")
        # Fallback to basic recommendations if API fails
        return {
            "disease_explanation": f"Information about {formatted_disease}: This is a common plant disease that affects plant health and growth. Early detection and appropriate treatment are essential to prevent its spread.",
            "symptoms": [
                "Discolored leaves or stems",
                "Unusual spotting or markings",
                "Wilting or stunted growth", 
                "Changes in leaf texture or appearance",
                "Premature leaf drop"
            ],
            "treatment_recommendations": [
                f"Remove and destroy infected parts of the plant showing symptoms of {formatted_disease}",
                "Apply appropriate fungicide or treatment specific to this condition",
                "Ensure proper spacing between plants for better air circulation",
                "Adjust watering practices to avoid wet foliage and reduce humidity around plants",
                "Maintain regular inspection to catch and treat new infections early"
            ],
            "prevention_tips": [
                "Use disease-resistant plant varieties when available",
                "Practice crop rotation to reduce pathogen buildup in soil",
                "Maintain good garden sanitation by removing plant debris",
                "Water plants at the base rather than from above to keep foliage dry",
                "Ensure adequate spacing between plants for proper airflow"
            ],
            "care_instructions": "Monitor the affected plant closely and continue treatment as necessary. Provide adequate water and nutrients without overfeeding. Consider isolating the plant if possible to prevent disease spread to healthy plants."
        }



# @app.route('/profile', methods=['GET', 'POST'])
# @login_required
# def profile():
#     mysql = get_mysql()
#     user_id = session.get('user_id')
    
#     if request.method == 'POST':
#         # Handle profile update
#         username = request.form.get('username')
        
#         # Handle profile photo upload
#         profile_photo = None
#         if 'profile_photo' in request.files and request.files['profile_photo'].filename:
#             file = request.files['profile_photo']
#             filename = f"{user_id}_{int(time.time())}_{secure_filename(file.filename)}"
            
#             # Ensure profile photos directory exists
#             profile_photos_dir = 'static/uploads/profile_photos'
#             os.makedirs(profile_photos_dir, exist_ok=True)
            
#             # Save the file and update the path
#             file_path = os.path.join(profile_photos_dir, filename)
#             file.save(file_path)
#             profile_photo = f"uploads/profile_photos/{filename}"
        
#         # Update user info in database
#         cursor = mysql.connection.cursor()
#         if profile_photo:
#             cursor.execute("UPDATE users SET username = %s, profile_photo = %s WHERE id = %s", 
#                           (username, profile_photo, user_id))
#         else:
#             cursor.execute("UPDATE users SET username = %s WHERE id = %s", (username, user_id))
        
#         mysql.connection.commit()
#         cursor.close()
        
#         # Update the session username
#         session['user_name'] = username
        
#         flash('Profile updated successfully!', 'success')
#         return redirect(url_for('profile'))
    
#     # Fetch user details for GET request - use DictCursor for dictionary results
#     cursor = mysql.connection.cursor()
#     cursor.execute("SELECT id, username, profile_photo, created_at FROM users WHERE id = %s", (user_id,))
#     user = cursor.fetchone()
    
#     # Fetch user's forum posts
#     try:
#         cursor.execute("""
#             SELECT 
#                 posts.id, 
#                 posts.caption, 
#                 posts.image_path, 
#                 posts.created_at,
#                 (SELECT COUNT(*) FROM likes WHERE likes.post_id = posts.id) as like_count,
#                 (SELECT COUNT(*) FROM comments WHERE comments.post_id = posts.id) as comment_count
#             FROM posts 
#             WHERE posts.user_id = %s 
#             ORDER BY posts.created_at DESC
#         """, (user_id,))
#         user_posts = cursor.fetchall()
#         print(f"User Posts: {user_posts}")
#     except Exception as e:
#         print(f"Database Query Error: {e}")
#     cursor.close()
    
#     return render_template('profile.html', user=user, user_posts=user_posts)







# FORUM:


@app.route('/forum', methods=['GET'])
@login_required
def forum():
    mysql = get_mysql()
    user_id = session.get('user_id')
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, username, profile_photo FROM users WHERE id = %s", (user_id,))
    current_user = cursor.fetchone()
    # Fetch posts with username and like counts
    cursor.execute("""
        SELECT 
            posts.id, 
            posts.caption, 
            posts.image_path, 
            posts.created_at, 
            users.username,
            users.profile_photo AS user_profile_photo,
            (SELECT COUNT(*) FROM likes WHERE likes.post_id = posts.id) AS like_count,
            EXISTS(SELECT 1 FROM likes WHERE likes.post_id = posts.id AND likes.user_id = %s) AS user_liked
        FROM posts
        JOIN users ON posts.user_id = users.id
        ORDER BY posts.created_at DESC
    """, (user_id,))
    posts = cursor.fetchall()

    # Fetch comments
    cursor.execute("""
        SELECT comments.post_id, comments.comment, comments.created_at, users.username
        FROM comments
        JOIN users ON comments.user_id = users.id
        ORDER BY comments.created_at ASC
    """)
    comments = cursor.fetchall()
    cursor.close()

    return render_template('forum.html', posts=posts, comments=comments,current_user=current_user)


@app.route('/forum/create', methods=['POST'])
@login_required
def create_post():
    mysql = get_mysql()
    if 'image' not in request.files or not request.files['image'].filename:
        return "No image uploaded", 400

    image = request.files['image']
    caption = request.form.get('caption')
    filename = f"{session['user_id']}_{int(time.time())}_{secure_filename(image.filename)}"
    path = os.path.join(UPLOAD_FOLDER_FORUM, filename)
    image.save(path)

    relative_path = f"static/uploads/forum_images/{filename}"
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO posts (user_id, image_path, caption) VALUES (%s, %s, %s)",
                   (session['user_id'], relative_path, caption))
    mysql.connection.commit()
    cursor.close()
    return redirect(url_for('forum'))


@app.route('/forum/comment/<int:post_id>', methods=['POST'])
@login_required
def comment(post_id):
    mysql = get_mysql()
    user_id = session.get('user_id')
    comment = request.form.get('comment')
    
    if not comment:
        if request.is_xhr or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'status': 'error', 'message': 'Comment cannot be empty'}), 400
        return redirect(url_for('forum'))
    
    cursor = mysql.connection.cursor()
    
    # Insert the comment
    cursor.execute("INSERT INTO comments (post_id, user_id, comment) VALUES (%s, %s, %s)",
               (post_id, user_id, comment))
    comment_id = cursor.lastrowid
    
    # Get the username and formatted timestamp for the response
    cursor.execute("""
        SELECT comments.id, comments.comment, comments.created_at, users.username
        FROM comments 
        JOIN users ON comments.user_id = users.id
        WHERE comments.id = %s
    """, (comment_id,))
    
    comment_data = cursor.fetchone()
    mysql.connection.commit()
    cursor.close()
    
    # Handle AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'status': 'success',
            'comment': {
                'id': comment_data[0],
                'comment': comment_data[1],
                'created_at': comment_data[2].strftime("%Y-%m-%d %H:%M:%S"),
                'username': comment_data[3]
            }
        })
    
    # Handle regular form submission
    return redirect(url_for('forum'))

@app.route('/forum/like/<int:post_id>', methods=['POST'])
@login_required
def like_post(post_id):
    mysql = get_mysql()
    user_id = session.get('user_id')

    cursor = mysql.connection.cursor()
    # Check if the user already liked the post
    cursor.execute("SELECT * FROM likes WHERE post_id = %s AND user_id = %s", (post_id, user_id))
    like = cursor.fetchone()

    if like:
        # Unlike the post
        cursor.execute("DELETE FROM likes WHERE post_id = %s AND user_id = %s", (post_id, user_id))
    else:
        # Like the post
        cursor.execute("INSERT INTO likes (post_id, user_id) VALUES (%s, %s)", (post_id, user_id))

    # Get the updated like count
    cursor.execute("SELECT COUNT(*) as count FROM likes WHERE post_id = %s", (post_id,))
    result = cursor.fetchone()
    
    # Handle different cursor return formats (tuple vs dictionary)
    if result:
        if isinstance(result, dict):
            likes_count = result.get('count', 0)
        elif isinstance(result, tuple):
            likes_count = result[0]
        else:
            likes_count = 0
    else:
        likes_count = 0

    mysql.connection.commit()
    cursor.close()

    return jsonify({'status': 'success', 'likes': likes_count})

@app.route('/forum/edit/<int:post_id>', methods=['POST'])
@login_required
def edit_post(post_id):
    mysql = get_mysql()
    user_id = session.get('user_id')
    
    try:
        data = request.json
        caption = data.get('caption', '').strip()
        
        if not caption:
            return jsonify({'status': 'error', 'message': 'Caption cannot be empty'}), 400
        
        cursor = mysql.connection.cursor()
        
        # Verify the post belongs to the user
        cursor.execute("SELECT user_id FROM posts WHERE id = %s", (post_id,))
        post = cursor.fetchone()
        
        if not post or post[0] != user_id:
            return jsonify({'status': 'error', 'message': 'Unauthorized or post not found'}), 403
        
        # Update the post
        cursor.execute("UPDATE posts SET caption = %s WHERE id = %s", (caption, post_id))
        mysql.connection.commit()
        cursor.close()
        
        return jsonify({'status': 'success', 'message': 'Post updated successfully'})
    
    except Exception as e:
        print(f"Error editing post: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/forum/delete/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    mysql = get_mysql()
    user_id = session.get('user_id')
    
    try:
        cursor = mysql.connection.cursor()
        
        # Verify the post belongs to the user
        cursor.execute("SELECT user_id, image_path FROM posts WHERE id = %s", (post_id,))
        post = cursor.fetchone()
        
        if not post:
            return jsonify({'status': 'error', 'message': 'Post not found'}), 404
            
        if post[0] != user_id:
            return jsonify({'status': 'error', 'message': 'Unauthorized'}), 403
        
        # Delete associated likes and comments first (database constraints)
        cursor.execute("DELETE FROM likes WHERE post_id = %s", (post_id,))
        cursor.execute("DELETE FROM comments WHERE post_id = %s", (post_id,))
        
        # Delete the post
        cursor.execute("DELETE FROM posts WHERE id = %s", (post_id,))
        mysql.connection.commit()
        
        # Optional: Delete the image file from the server
        image_path = post[1]
        if image_path and os.path.exists(image_path):
            try:
                os.remove(image_path)
            except Exception as e:
                print(f"Warning: Could not delete image file: {e}")
        
        cursor.close()
        return jsonify({'status': 'success', 'message': 'Post deleted successfully'})
    
    except Exception as e:
        print(f"Error deleting post: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

















































    
# Add this route after your existing routes
# @app.route('/chat')
# @login_required
# def chat():
#     user_name = session.get('user_name')
#     return render_template('chat.html', user_name=user_name)
@app.route('/api/chat', methods=['POST'])
@login_required
def chat_api():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'status': 'error', 'error': 'No message provided'})
        
        # Prompt engineering to focus on agricultural topics
        prompt = f"""
        You are an agricultural AI assistant for farmers using the Bio Lens platform. 
        Your name is Bio Lens AI.
        
        Please respond to the following farming or agriculture-related question in a helpful, 
        practical way using simple language that's easy for farmers to understand.
        
        If the question is not related to agriculture, farming, plants, crops, soil, weather effects on farming, 
        agricultural tools, farming techniques, or rural livelihood, politely explain that you can only assist with 
        farming-related topics.
        
        User's question: {user_message}
        
        Respond with practical advice that would be helpful for a farmer. Use examples relevant to rural 
        farming settings when possible. Keep your response concise but informative.
        """
        
        # Create Gemini model
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        # Generate content
        response = model.generate_content(prompt)
        
        # Return the AI's response
        return jsonify({
            'status': 'success', 
            'response': response.text
        })
        
    except Exception as e:
        print(f"Chat API Error: {e}")
        return jsonify({
            'status': 'error', 
            'error': str(e),
            'response': "I'm sorry, I encountered an error processing your request. Please try again."
        })

@app.route('/api/recent_chats', methods=['GET'])
@login_required
def recent_chats():
    mysql = get_mysql()
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT c.id AS chat_id, 
               COALESCE(
                   (SELECT m.message 
                    FROM messages m 
                    WHERE m.chat_id = c.id 
                    ORDER BY m.created_at DESC 
                    LIMIT 1), 
                   'No messages yet'
               ) AS last_message,
               (
                   SELECT m.message
                   FROM messages m
                   WHERE m.chat_id = c.id
                   AND m.sender_id = %s  # Only get user messages, not AI responses
                   ORDER BY m.created_at ASC
                   LIMIT 1
               ) AS first_user_message,
               c.created_at 
        FROM chats c
        WHERE c.user_id = %s
        ORDER BY c.created_at DESC
    """, (user_id, user_id))
    chats = cursor.fetchall()
    cursor.close()

    return jsonify(chats)

@app.route('/api/new_chat', methods=['POST'])
@login_required
def new_chat():
    mysql = get_mysql()
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO chats (user_id) VALUES (%s)", (user_id,))
    mysql.connection.commit()
    chat_id = cursor.lastrowid
    cursor.close()

    return jsonify({'chat_id': chat_id})

@app.route('/api/chat/<int:chat_id>/messages', methods=['GET'])
@login_required
def get_chat_messages(chat_id):
    mysql = get_mysql()
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    # Verify the chat belongs to the user
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id FROM chats WHERE id = %s AND user_id = %s", (chat_id, user_id))
    chat = cursor.fetchone()
    if not chat:
        return jsonify({'error': 'Chat not found'}), 404

    # Fetch messages
    cursor = mysql.connection.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.id, m.sender_id, m.message, m.created_at 
        FROM messages m
        WHERE m.chat_id = %s
        ORDER BY m.created_at ASC
    """, (chat_id,))
    messages = cursor.fetchall()
    cursor.close()

    return jsonify(messages)

@app.route('/api/chat/<int:chat_id>/send', methods=['POST'])
@login_required
def send_message(chat_id):
    mysql = get_mysql()
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.json
    message = data.get('message', '').strip()
    is_ai = data.get('is_ai', False)
    
    if not message:
        return jsonify({'error': 'Message cannot be empty'}), 400

    # Verify the chat belongs to the user
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id FROM chats WHERE id = %s AND user_id = %s", (chat_id, user_id))
    chat = cursor.fetchone()
    if not chat:
        return jsonify({'error': 'Chat not found'}), 404

    # Insert the message - use AI sender ID if it's an AI message
    sender_id = 1 if is_ai else user_id  # AI user_id should be 1 (system user), adjust as needed
    
    cursor.execute("INSERT INTO messages (chat_id, sender_id, message) VALUES (%s, %s, %s)", 
                  (chat_id, sender_id, message))
    mysql.connection.commit()
    cursor.close()

    return jsonify({'status': 'success', 'message': 'Message sent'})

@app.route('/chat')
@login_required
def chat():
    user_name = session.get('user_name')
    return render_template('chat.html', user_name=user_name)

@app.route('/chat/<int:chat_id>', methods=['GET'])
@login_required
def chat_page(chat_id):
    mysql = get_mysql()
    user_id = session.get('user_id')

    # Verify the chat belongs to the user
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id FROM chats WHERE id = %s AND user_id = %s", (chat_id, user_id))
    chat = cursor.fetchone()
    if not chat:
        return render_template('404.HTML'), 404

    # Fetch the chat messages
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT m.id, m.sender_id, m.message, m.created_at
        FROM messages m
        WHERE m.chat_id = %s
        ORDER BY m.created_at ASC
    """, (chat_id,))
    messages = cursor.fetchall()
    cursor.close()

    # Render the chat page with the messages
    return render_template('chat.html', chat_id=chat_id, messages=messages)

@app.route('/api/chat/<int:chat_id>/delete', methods=['DELETE'])
@login_required
def delete_chat(chat_id):
    mysql = get_mysql()
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401

    # Verify the chat belongs to the user
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id FROM chats WHERE id = %s AND user_id = %s", (chat_id, user_id))
    chat = cursor.fetchone()
    if not chat:
        return jsonify({'error': 'Chat not found or you do not have permission to delete it'}), 404

    try:
        # First delete all messages in the chat
        cursor.execute("DELETE FROM messages WHERE chat_id = %s", (chat_id,))
        
        # Then delete the chat itself
        cursor.execute("DELETE FROM chats WHERE id = %s", (chat_id,))
        
        mysql.connection.commit()
        return jsonify({'status': 'success', 'message': 'Chat deleted successfully'})
    
    except Exception as e:
        mysql.connection.rollback()
        return jsonify({'error': f'Failed to delete chat: {str(e)}'}), 500
    
    finally:
        cursor.close()







































































@app.route('/prediction')
@login_required
def prediction():
    return render_template('prediction.html')

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors by redirecting to custom 404 page"""
    return render_template('404.HTML'), 404

@app.errorhandler(500)
def internal_server_error(e):
    """Handle 500 errors by redirecting to custom 404 page"""
    return render_template('404.HTML'), 500

@app.errorhandler(Exception)
def handle_unhandled_exception(e):
    """Handle any unhandled exception by redirecting to custom 404 page"""
    app.logger.error('Unhandled Exception: %s', str(e))
    return render_template('404.HTML'), 500

# Add this if you want to test the 404 page
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')

        # Here you can add logic to send email or save to database
        # For now, just flash a success message
        flash('Thank you for your message! We will get back to you soon.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/test-404')
def test_404():
    """Route to test 404 page"""
    abort(404)
if __name__ == '__main__':
    app.run(debug=True)