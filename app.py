from datetime import datetime
import streamlit as st
import pandas as pd
import folium
import io
import base64
import time
import random
import qrcode  # For generating QR codes
from PIL import Image, ImageDraw, ImageFont
from streamlit_folium import folium_static

# Helper functions for ticket generation and maps
def generate_qr_code(data):
    """Generate QR code image from string data"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    return img

def create_ticket_image(event, ticket_id):
    """Create a professional-looking ticket image"""
    # Create a new image with white background
    width, height = 1000, 450
    ticket = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(ticket)
    
    # Add colored header
    draw.rectangle([(0, 0), (width, 80)], fill=(30, 136, 229))
    
    try:
        # Try to load fonts - fall back to default if not available
        title_font = ImageFont.truetype("Arial Bold.ttf", 36)
        header_font = ImageFont.truetype("Arial.ttf", 24)
        info_font = ImageFont.truetype("Arial.ttf", 20)
        small_font = ImageFont.truetype("Arial.ttf", 16)
    except IOError:
        # Use default font if custom font not available
        title_font = ImageFont.load_default()
        header_font = ImageFont.load_default()
        info_font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Add event title
    draw.text((20, 20), "EventFlow AI", fill=(255, 255, 255), font=title_font)
    draw.text((width-200, 30), "E-TICKET", fill=(255, 255, 255), font=header_font)
    
    # Event details
    draw.text((30, 100), event['name'], fill=(0, 0, 0), font=header_font)
    draw.text((30, 140), f"Date: {event['date']}", fill=(0, 0, 0), font=info_font)
    draw.text((30, 170), f"Time: 09:00 AM - 05:00 PM", fill=(0, 0, 0), font=info_font)
    draw.text((30, 200), f"Location: {event['location']}", fill=(0, 0, 0), font=info_font)
    draw.text((30, 230), f"Category: {event['category']}", fill=(0, 0, 0), font=info_font)
    
    # Add QR code
    qr_img = generate_qr_code(f"EVENTFLOW-{event['id']}-{ticket_id}")
    qr_pos = (width - qr_img.size[0] - 50, 130)
    ticket.paste(qr_img, qr_pos)
    
    # Add ticket ID below QR code
    text_width = draw.textlength(f"ID: {ticket_id}", font=small_font)
    draw.text((width - 50 - qr_img.size[0]/2 - text_width/2, 130 + qr_img.size[1] + 10), 
              f"ID: {ticket_id}", fill=(0, 0, 0), font=small_font)
    
    # Add divider
    draw.line([(20, height - 100), (width - 20, height - 100)], fill=(200, 200, 200), width=2)
    
    # Add footer text
    draw.text((30, height - 80), "Thank you for registering! Please present this ticket at the event entrance.", 
              fill=(100, 100, 100), font=small_font)
    draw.text((30, height - 50), "For questions or assistance: support@eventflow.ai", 
              fill=(100, 100, 100), font=small_font)
    
    # Add decorative elements
    draw.rectangle([(0, height - 10), (width, height)], fill=(30, 136, 229))
    
    return ticket

def get_image_download_link(img, filename, text):
    """Generate a link to download an image"""
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    href = f'<a href="data:image/png;base64,{img_str}" download="{filename}">{text}</a>'
    return href

def create_static_map(lat, lon, zoom=13, width=800, height=400):
    """Create a folium map centered at given coordinates"""
    m = folium.Map(location=[lat, lon], zoom_start=zoom, width=width, height=height)
    # Add a marker for the event location
    folium.Marker(
        [lat, lon], 
        popup="Event Location",
        tooltip="Event Location",
        icon=folium.Icon(color="blue", icon="info-sign")
    ).add_to(m)
    
    # Add a circle around the venue
    folium.Circle(
        radius=500,
        location=[lat, lon],
        color="blue",
        fill=True,
    ).add_to(m)
    
    return m

def get_google_maps_embed_html(lat, lng, api_key, width="100%", height="450"):
    """Generate HTML for embedding Google Maps with API key"""
    return f"""
    <iframe 
        width="{width}" 
        height="{height}" 
        style="border:0" 
        loading="lazy" 
        allowfullscreen 
        src="https://www.google.com/maps/embed/v1/place?key={api_key}&q={lat},{lng}">
    </iframe>
    """

# Initialize session state variables if they don't exist
if 'users' not in st.session_state:
    st.session_state.users = {
        'administrators': [],
        'organisers': [],
        'attendees': []
    }

if 'events' not in st.session_state:
    st.session_state.events = []

if 'current_user' not in st.session_state:
    st.session_state.current_user = None

if 'current_user_type' not in st.session_state:
    st.session_state.current_user_type = None

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

if 'active_tab' not in st.session_state:
    st.session_state.active_tab = "Login/Register"

# Function to save data (simulation)
def save_data():
    # In a real application, this would save to a database
    pass

# Custom CSS for better appearance
st.markdown("""
<style>
    .main-header {
        font-size: 42px;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 30px;
        text-shadow: 1px 1px 2px #ccc;
    }
    .sub-header {
        font-size: 28px;
        font-weight: bold;
        color: #333;
        margin-bottom: 20px;
    }
    .card {
        background-color: #f9f9f9;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    .success-message {
        color: #4CAF50;
        font-weight: bold;
    }
    .error-message {
        color: #F44336;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Main App Header
st.markdown('<div class="main-header">EventFlow AI</div>', unsafe_allow_html=True)
st.markdown('#### AI-Powered Event Management System')

# Navigation tabs
tabs = ["Login/Register", "Dashboard", "About"]
selected_tab = st.session_state.active_tab

# Horizontal tabs
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("Login/Register", key="tab1", 
                help="Login or create a new account",
                type="primary" if selected_tab == "Login/Register" else "secondary"):
        st.session_state.active_tab = "Login/Register"
        st.rerun()
with col2:
    if st.button("Dashboard", key="tab2", 
                help="Access your personalized dashboard",
                disabled=not st.session_state.authenticated,
                type="primary" if selected_tab == "Dashboard" else "secondary"):
        st.session_state.active_tab = "Dashboard"
        st.rerun()
with col3:
    if st.button("About", key="tab3", 
                help="Learn more about EventFlow AI",
                type="primary" if selected_tab == "About" else "secondary"):
        st.session_state.active_tab = "About"
        st.rerun()

st.divider()

# Login/Register Tab
if st.session_state.active_tab == "Login/Register":
    st.markdown('<div class="sub-header">Welcome to EventFlow AI</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Login")
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Password", type="password", key="login_password")
        login_user_type = st.selectbox("User Type", ["Administrator", "Organiser", "Attendee"], key="login_user_type")
        
        if st.button("Login", key="login_button"):
            # Simple authentication logic (would be more secure in a real app)
            if login_email and login_password:
                st.success(f"Successfully logged in as {login_user_type.lower()}: {login_email}")
                st.session_state.authenticated = True
                st.session_state.current_user = login_email
                st.session_state.current_user_type = login_user_type.lower()
                st.session_state.active_tab = "Dashboard"
                time.sleep(1)
                st.rerun()
            else:
                st.error("Please fill in all fields")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Register")
        reg_user_type = st.selectbox("I want to register as", ["Administrator", "Organiser", "Attendee"], key="reg_user_type")
        reg_name = st.text_input("Full Name")
        reg_email = st.text_input("Email", key="reg_email")
        reg_password = st.text_input("Password", type="password", key="reg_password")
        reg_confirm_password = st.text_input("Confirm Password", type="password")
        
        # Additional fields based on user type
        if reg_user_type == "Administrator":
            reg_admin_code = st.text_input("Administrator Code", help="Special code required for administrator registration")
        elif reg_user_type == "Organiser":
            reg_company = st.text_input("Company/Organization Name")
            reg_position = st.text_input("Your Position")
        elif reg_user_type == "Attendee":
            reg_interests = st.multiselect("Event Interests", 
                                          ["Business", "Technology", "Arts", "Education", 
                                           "Health", "Sports", "Food", "Entertainment"])
        
        if st.button("Register", key="register_button"):
            if not all([reg_name, reg_email, reg_password, reg_confirm_password]):
                st.error("Please fill in all required fields")
            elif reg_password != reg_confirm_password:
                st.error("Passwords don't match")
            elif reg_user_type == "Administrator" and reg_admin_code != "ADMIN123":
                st.error("Invalid administrator code")
            else:
                # Register the user (in a real app, this would involve database operations)
                new_user = {
                    "name": reg_name,
                    "email": reg_email,
                    "registered_on": datetime.now().strftime("%Y-%m-%d"),
                    "user_type": reg_user_type.lower()
                }
                
                # Add user-type specific data
                if reg_user_type == "Organiser":
                    new_user["company"] = reg_company
                    new_user["position"] = reg_position
                elif reg_user_type == "Attendee":
                    new_user["interests"] = reg_interests
                
                # Add to appropriate list
                st.session_state.users[f"{reg_user_type.lower()}s"].append(new_user)
                save_data()
                
                st.success(f"Successfully registered as {reg_user_type}!")
                st.session_state.authenticated = True
                st.session_state.current_user = reg_email
                st.session_state.current_user_type = reg_user_type.lower()
                st.session_state.active_tab = "Dashboard"
                time.sleep(1)
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# Dashboard Tab
elif st.session_state.active_tab == "Dashboard" and st.session_state.authenticated:
    st.markdown(f'<div class="sub-header">Welcome to your {st.session_state.current_user_type.capitalize()} Dashboard</div>', unsafe_allow_html=True)
    
    # Administrator Dashboard
    if st.session_state.current_user_type == "administrator":
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Event Approval Center")
        
        # Mock data for pending events
        if 'pending_events' not in st.session_state:
            st.session_state.pending_events = [
                {"id": 101, "name": "Tech Conference 2025", "organiser": "TechCorp Inc.", "date": "2025-06-15", "venue": "Digital Convention Center", "expected_attendees": 500},
                {"id": 102, "name": "Music Festival", "organiser": "SoundWave Productions", "date": "2025-07-22", "venue": "City Park", "expected_attendees": 2000},
                {"id": 103, "name": "Healthcare Summit", "organiser": "MedAssociation", "date": "2025-05-10", "venue": "Grand Hotel Conference Hall", "expected_attendees": 300}
            ]
        
        event_to_review = st.selectbox("Select event to review", 
                                      [f"{event['id']} - {event['name']}" for event in st.session_state.pending_events])
        
        if event_to_review:
            event_id = int(event_to_review.split(" - ")[0])
            selected_event = next((e for e in st.session_state.pending_events if e["id"] == event_id), None)
            
            if selected_event:
                st.write("### Event Details")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Organiser:** {selected_event['organiser']}")
                    st.write(f"**Date:** {selected_event['date']}")
                    st.write(f"**Venue:** {selected_event['venue']}")
                with col2:
                    st.write(f"**Expected Attendees:** {selected_event['expected_attendees']}")
                    st.write(f"**Resources Requested:** Audio-Visual Equipment, Catering")
                    st.write(f"**Status:** Awaiting Approval")
                
                st.divider()
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("Approve Event", key="approve", type="primary"):
                        st.success(f"Event #{event_id} approved successfully!")
                        # In real app, this would update the database
                        st.session_state.pending_events = [e for e in st.session_state.pending_events if e["id"] != event_id]
                        time.sleep(1)
                        st.rerun()
                with col2:
                    if st.button("Request More Info", key="more_info"):
                        st.info("Request for more information sent to organiser.")
                with col3:
                    if st.button("Decline", key="decline", type="secondary"):
                        reason = st.text_area("Reason for declining")
                        if st.button("Confirm Decline", key="confirm_decline"):
                            if reason:
                                st.warning(f"Event #{event_id} declined. Notification sent to organiser.")
                                # In real app, this would update the database
                                st.session_state.pending_events = [e for e in st.session_state.pending_events if e["id"] != event_id]
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error("Please provide a reason for declining.")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Resource Management")
        resource_type = st.selectbox("Resource Type", ["Venues", "Equipment", "Staff", "Vendors"])
        
        if resource_type:
            st.write(f"### {resource_type} Dashboard")
            # Mock data visualization
            st.bar_chart({
                "Available": [15, 10, 8, 12, 7],
                "In Use": [5, 3, 7, 2, 6]
            })
            
            st.write("#### Resource Allocation")
            col1, col2 = st.columns(2)
            with col1:
                resource_name = st.selectbox("Select Resource", ["Main Hall", "Conference Room A", "Auditorium", "Outdoor Pavilion"])
            with col2:
                assign_to = st.selectbox("Assign to Event", ["Tech Conference 2025", "Healthcare Summit", "Annual Meeting"])
            
            if st.button("Assign Resource"):
                st.success(f"{resource_name} assigned to {assign_to} successfully!")
        st.markdown('</div>', unsafe_allow_html=True)

    # Organiser Dashboard
    elif st.session_state.current_user_type == "organiser":
        tabs = st.tabs(["Event Creation", "Event Management", "Budget Planning", "Venue Preview"])
        
        with tabs[0]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Create New Event")
            
            event_name = st.text_input("Event Name")
            event_type = st.selectbox("Event Type", ["Conference", "Workshop", "Festival", "Exhibition", "Corporate", "Social"])
            
            col1, col2 = st.columns(2)
            with col1:
                event_format = st.selectbox("Format", ["In-person", "Virtual", "Hybrid"])
                event_date = st.date_input("Event Date")
            with col2:
                expected_attendees = st.number_input("Expected Attendees", min_value=1, value=100)
                event_duration = st.number_input("Duration (hours)", min_value=1, max_value=72, value=4)
            
            st.write("### Venue Requirements")
            venue_capacity = st.slider("Minimum Venue Capacity", 10, 5000, 150)
            required_facilities = st.multiselect("Required Facilities", 
                                               ["Wi-Fi", "Audio/Visual Equipment", "Stage", "Seating", 
                                                "Catering Services", "Parking", "Accessibility Features"])
            
            if st.button("Find Suitable Venues"):
                # Mock data for venues
                venues = [
                    {"name": "Grand Conference Center", "capacity": 500, "cost": "$2,500", "distance": "5.2 miles"},
                    {"name": "Business Hub", "capacity": 200, "cost": "$1,200", "distance": "2.8 miles"},
                    {"name": "City Hall Annex", "capacity": 300, "cost": "$1,800", "distance": "4.1 miles"}
                ]
                
                st.write("### Recommended Venues")
                venue_df = pd.DataFrame(venues)
                st.dataframe(venue_df)
                
                selected_venue = st.selectbox("Select Venue", [venue["name"] for venue in venues])
                
                if st.button("Submit Event for Approval"):
                    if not event_name:
                        st.error("Please provide an event name")
                    else:
                        st.success("Event submitted for administrator approval!")
                        # In a real app, this would create a database entry
            st.markdown('</div>', unsafe_allow_html=True)
            
        with tabs[1]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Manage Your Events")
            
            # Mock events data
            events = [
                {"id": 201, "name": "Annual Sales Conference", "date": "2025-08-15", "status": "Approved", "attendees": 120, "venue": "Business Hub", "expected_guests": 150, "time": "09:00 - 17:00", "description": "Annual conference for sales team and partners.", "contact_email": "sales@example.com", "contact_phone": "555-123-4567"},
                {"id": 202, "name": "Product Launch", "date": "2025-09-22", "status": "Pending Approval", "attendees": 250, "venue": "TBD", "expected_guests": 300, "time": "14:00 - 18:00", "description": "Launch event for our new product line.", "contact_email": "product@example.com", "contact_phone": "555-987-6543"},
                {"id": 203, "name": "Team Building Workshop", "date": "2025-07-10", "status": "Planning", "attendees": 45, "venue": "Mountain Retreat Center", "expected_guests": 50, "time": "10:00 - 16:00", "description": "Team building activities and workshops.", "contact_email": "hr@example.com", "contact_phone": "555-456-7890"}
            ]
            
            event_df = pd.DataFrame(events)
            st.dataframe(event_df)
            
            selected_event_id = st.selectbox("Select Event to Manage", 
                                           [f"{event['id']} - {event['name']}" for event in events])
            
            if selected_event_id:
                event_id = int(selected_event_id.split(" - ")[0])
                selected_event = next((e for e in events if e["id"] == event_id), None)
                
                if selected_event:
                    st.write(f"### Managing: {selected_event['name']}")
                    
                    # Add "Event Details" tab and "Contracts" tab
                    event_tabs = st.tabs(["Overview", "Edit Event", "Guest List", "Event Details", "Contracts", "Schedule", "Tasks", "Staff"])
                    
                    with event_tabs[0]:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Days Until Event", "45")
                            st.metric("Budget Used", "65%")
                        with col2:
                            st.metric("RSVP Rate", "72%")
                            st.metric("Tasks Completed", "18/30")
                    
                    with event_tabs[1]:
                        st.write("### Edit Event Specifications")
                        
                        # Create a form for editing the event details
                        with st.form("edit_event_form"):
                            event_name = st.text_input("Event Name", value=selected_event['name'])
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                event_date = st.date_input("Event Date", 
                                                         value=datetime.strptime(selected_event['date'], "%Y-%m-%d"))
                                event_time = st.text_input("Event Time", value=selected_event['time'])
                            with col2:
                                expected_guests = st.number_input("Expected Guests", 
                                                                min_value=1, 
                                                                value=selected_event['expected_guests'])
                                event_venue = st.text_input("Venue", value=selected_event['venue'])
                            
                            event_description = st.text_area("Event Description", value=selected_event.get('description', ''))
                            
                            st.write("### Contact Information")
                            col1, col2 = st.columns(2)
                            with col1:
                                contact_email = st.text_input("Contact Email", 
                                                            value=selected_event.get('contact_email', ''))
                            with col2:
                                contact_phone = st.text_input("Contact Phone", 
                                                            value=selected_event.get('contact_phone', ''))
                            
                            submitted = st.form_submit_button("Save Changes")
                            if submitted:
                                # In a real app, this would update the database
                                # For now, we'll just show a success message
                                st.success("Event details updated successfully!")
                                
                                # Update the event in our mock data
                                for i, event in enumerate(events):
                                    if event['id'] == event_id:
                                        events[i].update({
                                            'name': event_name,
                                            'date': event_date.strftime("%Y-%m-%d"),
                                            'expected_guests': expected_guests,
                                            'venue': event_venue,
                                            'time': event_time,
                                            'description': event_description,
                                            'contact_email': contact_email,
                                            'contact_phone': contact_phone
                                        })
                                        break
                                
                                # Update the dataframe
                                event_df = pd.DataFrame(events)
                    
                    with event_tabs[2]:
                        st.write("#### Attendance Tracking")
                        
                        # Initialize guest list in session state if not exists
                        event_key = f"event_guests_{event_id}"
                        if event_key not in st.session_state:
                            # Mock guest data
                            st.session_state[event_key] = [
                                {"name": "John Smith", "email": "john@example.com", "status": "Confirmed", "dietary": "None"},
                                {"name": "Sarah Johnson", "email": "sarah@example.com", "status": "Confirmed", "dietary": "Vegetarian"},
                                {"name": "Michael Lee", "email": "michael@example.com", "status": "Pending", "dietary": "Gluten-free"}
                            ]
                        
                        # Create tabs for guest management
                        guest_tabs = st.tabs(["Guest List", "Import Guests", "Add Guest", "Send Communications"])
                        
                        with guest_tabs[0]:
                            # Display the guest list
                            guests = st.session_state[event_key]
                            guest_df = pd.DataFrame(guests)
                            st.dataframe(guest_df, use_container_width=True)
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                st.download_button("Export Guest List", guest_df.to_csv(index=False), "guest_list.csv")
                            with col2:
                                st.button("Send Reminder to Pending RSVPs")
                        
                        with guest_tabs[1]:
                            st.write("### Import Guest List from CSV")
                            st.write("Upload a CSV file with your guest information. The file should include columns for name, email, and optionally status and dietary requirements.")
                            
                            # Create example CSV for download
                            example_data = pd.DataFrame([
                                {"name": "John Example", "email": "john@example.com", "status": "Confirmed", "dietary": "None"},
                                {"name": "Jane Example", "email": "jane@example.com", "status": "Pending", "dietary": "Vegetarian"}
                            ])
                            
                            st.download_button(
                                "Download Template CSV",
                                example_data.to_csv(index=False),
                                "guest_list_template.csv",
                                help="Download this template to see the expected format"
                            )
                            
                            # File uploader
                            uploaded_file = st.file_uploader("Choose a CSV file", type="csv", key=f"guest_upload_{event_id}")
                            
                            if uploaded_file is not None:
                                try:
                                    # Read the CSV file
                                    import_df = pd.read_csv(uploaded_file)
                                    
                                    # Validate required columns
                                    required_columns = ["name", "email"]
                                    missing_columns = [col for col in required_columns if col not in [c.lower() for c in import_df.columns]]
                                    
                                    if missing_columns:
                                        st.error(f"Missing required columns: {', '.join(missing_columns)}. Please make sure your CSV has these columns.")
                                    else:
                                        # Normalize column names (case-insensitive)
                                        column_mapping = {}
                                        for col in import_df.columns:
                                            if col.lower() == "name":
                                                column_mapping[col] = "name"
                                            elif col.lower() == "email":
                                                column_mapping[col] = "email"
                                            elif col.lower() in ["status", "rsvp", "attendance"]:
                                                column_mapping[col] = "status"
                                            elif col.lower() in ["dietary", "food", "diet", "dietary restrictions", "dietary_restrictions"]:
                                                column_mapping[col] = "dietary"
                                        
                                        import_df.rename(columns=column_mapping, inplace=True)
                                        
                                        # Preview the data
                                        st.write("### Data Preview")
                                        st.dataframe(import_df.head(5), use_container_width=True)
                                        
                                        # Show import options
                                        import_option = st.radio(
                                            "Import Option",
                                            ["Append to existing guest list", "Replace existing guest list"],
                                            key=f"import_option_{event_id}"
                                        )
                                        
                                        # Handle duplicate emails
                                        duplicate_option = st.radio(
                                            "If duplicate emails are found:",
                                            ["Skip duplicates", "Update existing entries"],
                                            key=f"duplicate_option_{event_id}"
                                        )
                                        
                                        # Default status for new guests
                                        if "status" not in import_df.columns:
                                            default_status = st.selectbox(
                                                "Default status for new guests:",
                                                ["Invited", "Pending", "Confirmed", "Declined"],
                                                index=0,
                                                key=f"default_status_{event_id}"
                                            )
                                        
                                        # Process the import
                                        if st.button("Import Guests", key=f"process_import_{event_id}"):
                                            with st.spinner("Importing guests..."):
                                                # Ensure all required columns exist
                                                if "status" not in import_df.columns:
                                                    import_df["status"] = default_status
                                                if "dietary" not in import_df.columns:
                                                    import_df["dietary"] = "None"
                                                
                                                # Convert DataFrame to list of dictionaries
                                                new_guests = import_df.to_dict(orient="records")
                                                
                                                if import_option == "Replace existing guest list":
                                                    st.session_state[event_key] = new_guests
                                                    st.success(f"Successfully imported {len(new_guests)} guests, replacing the existing guest list.")
                                                else:  # Append option
                                                    # Handle duplicates
                                                    existing_guests = st.session_state[event_key]
                                                    existing_emails = {guest["email"].lower() for guest in existing_guests}
                                                    
                                                    added_count = 0
                                                    updated_count = 0
                                                    skipped_count = 0
                                                    
                                                    for new_guest in new_guests:
                                                        email = new_guest["email"].lower()
                                                        
                                                        if email in existing_emails:
                                                            if duplicate_option == "Skip duplicates":
                                                                skipped_count += 1
                                                                continue
                                                            else:  # Update existing
                                                                for i, guest in enumerate(existing_guests):
                                                                    if guest["email"].lower() == email:
                                                                        existing_guests[i] = new_guest
                                                                        updated_count += 1
                                                                        break
                                                        else:
                                                            existing_guests.append(new_guest)
                                                            existing_emails.add(email)
                                                            added_count += 1
                                                    
                                                    st.session_state[event_key] = existing_guests
                                                    st.success(f"Import complete: {added_count} guests added, {updated_count} updated, {skipped_count} skipped.")
                                
                                except Exception as e:
                                    st.error(f"Error importing CSV file: {str(e)}")
                            
                            st.info("Make sure your CSV file has columns for 'name' and 'email' at minimum. 'status' and 'dietary' columns are optional.")
                        
                        with guest_tabs[2]:
                            st.write("### Add Individual Guest")
                            
                            # Create a form for adding a new guest
                            with st.form("add_guest_form"):
                                guest_name = st.text_input("Guest Name")
                                guest_email = st.text_input("Guest Email")
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    guest_status = st.selectbox("Status", ["Invited", "Pending", "Confirmed", "Declined"])
                                with col2:
                                    guest_dietary = st.selectbox("Dietary Requirements", ["None", "Vegetarian", "Vegan", "Gluten-free", "Halal", "Kosher", "Other"])
                                
                                if guest_dietary == "Other":
                                    guest_dietary_other = st.text_input("Please specify dietary requirements")
                                
                                submit_button = st.form_submit_button("Add Guest")
                                
                                if submit_button:
                                    if not guest_name or not guest_email:
                                        st.error("Please provide both name and email.")
                                    else:
                                        # Add the new guest
                                        new_guest = {
                                            "name": guest_name,
                                            "email": guest_email,
                                            "status": guest_status,
                                            "dietary": guest_dietary if guest_dietary != "Other" else guest_dietary_other
                                        }
                                        
                                        # Check for duplicate email
                                        existing_guests = st.session_state[event_key]
                                        existing_emails = {guest["email"].lower() for guest in existing_guests}
                                        
                                        if guest_email.lower() in existing_emails:
                                            st.warning(f"A guest with email '{guest_email}' already exists in the guest list.")
                                        else:
                                            st.session_state[event_key].append(new_guest)
                                            st.success(f"Guest '{guest_name}' has been added to the guest list.")
                        
                        with guest_tabs[3]:
                            st.write("### Send Communications")
                            
                            communication_type = st.selectbox(
                                "Communication Type",
                                ["Invitation", "Reminder", "Update", "Thank You", "Custom"]
                            )
                            
                            # Filter options
                            st.write("### Select Recipients")
                            recipient_filter = st.multiselect(
                                "Filter by Status",
                                ["All", "Invited", "Pending", "Confirmed", "Declined"],
                                default=["All"]
                            )
                            
                            if "All" not in recipient_filter:
                                filtered_guests = [g for g in st.session_state[event_key] if g["status"] in recipient_filter]
                            else:
                                filtered_guests = st.session_state[event_key]
                            
                            st.write(f"Selected Recipients: {len(filtered_guests)}")
                            
                            if communication_type == "Custom":
                                email_subject = st.text_input("Email Subject")
                                email_body = st.text_area("Email Body", height=200)
                            else:
                                templates = {
                                    "Invitation": {
                                        "subject": f"You're Invited: {selected_event['name']}",
                                        "body": f"""Dear {{name}},

We're excited to invite you to {selected_event['name']}!

Date: {selected_event['date']}
Time: {selected_event['time']}
Venue: {selected_event['venue']}

Please RSVP by clicking the link below.

Best regards,
The Event Team"""
                                    },
                                    "Reminder": {
                                        "subject": f"Reminder: {selected_event['name']}",
                                        "body": f"""Dear {{name}},

This is a friendly reminder about {selected_event['name']} coming up soon.

Date: {selected_event['date']}
Time: {selected_event['time']}
Venue: {selected_event['venue']}

We look forward to seeing you there!

Best regards,
The Event Team"""
                                    },
                                    "Update": {
                                        "subject": f"Important Update: {selected_event['name']}",
                                        "body": f"""Dear {{name}},

We have important updates regarding {selected_event['name']}.

[Insert update details here]

If you have any questions, please don't hesitate to reach out.

Best regards,
The Event Team"""
                                    },
                                    "Thank You": {
                                        "subject": f"Thank You for Attending {selected_event['name']}",
                                        "body": f"""Dear {{name}},

Thank you for attending {selected_event['name']}! We hope you had a great experience.

We value your feedback. Please take a moment to complete our short survey.

Best regards,
The Event Team"""
                                    }
                                }
                                
                                email_subject = templates[communication_type]["subject"]
                                email_body = templates[communication_type]["body"]
                                
                                st.text_input("Email Subject", value=email_subject, key=f"subject_{communication_type}")
                                st.text_area("Email Body", value=email_body, height=200, key=f"body_{communication_type}")
                            
                            if st.button("Send Email", key=f"send_email_{event_id}"):
                                with st.spinner("Sending emails..."):
                                    time.sleep(2)  # Simulate sending
                                    st.success(f"Successfully sent emails to {len(filtered_guests)} recipients.")
                    
                    # Enhanced Event Details tab
                    with event_tabs[3]:
                        st.write("### Event Details and Location Information")
                        
                        # Initialize venue details in session state if not exists
                        venue_key = f"venue_details_{event_id}"
                        if venue_key not in st.session_state:
                            # Default venue information
                            st.session_state[venue_key] = {
                                "address": "123 Event Street, City, Country",
                                "coordinates": {"lat": 40.7128, "lng": -74.0060},  # Default to NYC
                                "parking_available": True,
                                "parking_fee": "$20 per day",
                                "public_transport": "Bus lines 42, 101 stop nearby. Subway station 'Event Center' is a 5-minute walk.",
                                "accessibility": "Wheelchair accessible entrance and facilities",
                                "nearby_hotels": ["Grand Hotel (0.5 miles)", "City Lodge (1.2 miles)", "Comfort Inn (2.0 miles)"],
                                "nearby_restaurants": ["Event Café", "City Diner", "The Local Grill"],
                                "nearby_attractions": ["City Park", "Museum of Modern Art", "Shopping Mall"],
                                "transportation": {
                                    "airport": "International Airport (15 miles away)",
                                    "train_station": "Central Station (3 miles away)",
                                    "bus_terminal": "City Bus Terminal (1 mile away)"
                                },
                                "google_maps_url": "https://maps.google.com/?q=40.7128,-74.0060"
                            }
                        
                        venue_details = st.session_state[venue_key]
                        
                        # Create tabs for different aspects of venue details
                        venue_tabs = st.tabs(["Basic Information", "Transportation", "Google Maps", "Nearby Amenities", "Accessibility"])
                        
                        with venue_tabs[0]:
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                venue_name = st.text_input("Venue Name", value=selected_event['venue'])
                                venue_address = st.text_input("Address", value=venue_details["address"])
                                venue_capacity = st.number_input("Venue Capacity", min_value=10, value=500)
                                
                            with col2:
                                lat = st.number_input("Latitude", value=venue_details["coordinates"]["lat"], format="%.6f")
                                lng = st.number_input("Longitude", value=venue_details["coordinates"]["lng"], format="%.6f")
                                venue_type = st.selectbox("Venue Type", ["Conference Center", "Hotel", "Theater", "Stadium", "University", "Restaurant", "Other"])
                            
                            venue_description = st.text_area("Venue Description", value="Describe the venue and any special features.")
                            
                            # Venue timing details
                            st.subheader("Event Timing")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                event_date = st.date_input("Event Date", value=datetime.strptime(selected_event['date'], "%Y-%m-%d"))
                                doors_open = st.time_input("Doors Open", value=datetime.strptime("08:00", "%H:%M").time())
                            with col2:
                                event_start = st.time_input("Event Start", value=datetime.strptime("09:00", "%H:%M").time())
                                event_end = st.time_input("Event End", value=datetime.strptime("17:00", "%H:%M").time())
                            with col3:
                                setup_time = st.time_input("Setup Start", value=datetime.strptime("07:00", "%H:%M").time())
                                teardown_time = st.time_input("Teardown End", value=datetime.strptime("19:00", "%H:%M").time())
                            
                            # Venue contact details
                            st.subheader("Venue Contact Details")
                            col1, col2 = st.columns(2)
                            with col1:
                                venue_contact_name = st.text_input("Contact Person", value="John Manager")
                                venue_contact_email = st.text_input("Contact Email", value="venue@example.com")
                            with col2:
                                venue_contact_phone = st.text_input("Contact Phone", value="555-123-4567")
                                venue_website = st.text_input("Venue Website", value="https://venue-example.com")
                            
                            # Simulated map display
                            st.write("### Venue Map")
                            st.info("Map would display here in the actual application. For now, we're showing placeholder content.")
                            map_placeholder = f"https://via.placeholder.com/800x400?text=Map+of+{venue_name.replace(' ', '+')}"
                            st.image(map_placeholder, use_column_width=True)
                        
                        with venue_tabs[1]:
                            st.write("### Transportation Options")
                            st.write("Help attendees understand how to get to the venue by providing transportation information.")
                            
                            transportation = venue_details["transportation"]
                            
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                airport = st.text_input("Nearest Airport", value=transportation["airport"])
                                train_station = st.text_input("Nearest Train Station", value=transportation["train_station"])
                                bus_terminal = st.text_input("Nearest Bus Terminal", value=transportation["bus_terminal"])
                                subway_station = st.text_input("Nearest Subway/Metro", value="Central Station (0.5 miles)")
                            
                            with col2:
                                parking = st.checkbox("Parking Available", value=venue_details["parking_available"])
                                if parking:
                                    parking_fee = st.text_input("Parking Fee", value=venue_details["parking_fee"])
                                    parking_spots = st.number_input("Available Parking Spots", min_value=10, value=200)
                                
                                public_transport = st.text_area(
                                    "Public Transportation Details", 
                                    value=venue_details["public_transport"], 
                                    height=100
                                )
                                
                                ride_sharing = st.text_input("Ride Sharing Pick-up/Drop-off", value="Main entrance")
                            
                            st.write("### Transportation Cost Calculator")
                            st.write("Add estimated costs for different transportation methods to help attendees plan their trip.")
                            
                            # Transportation cost calculator
                            with st.form("transportation_cost_calculator"):
                                st.write("Set estimated costs for attendees traveling from different locations:")
                                
                                transportation_method = st.selectbox(
                                    "Transportation Method",
                                    ["Flight", "Train", "Bus", "Car"],
                                    key="transport_method"
                                )
                                
                                # Different inputs based on transportation method
                                if transportation_method == "Flight":
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        close_airports = st.text_area("Nearby Airport Codes", value="JFK, LGA, EWR", height=80)
                                    with col2:
                                        avg_flight_cost = st.number_input("Average Flight Cost ($)", value=350)
                                    with col3:
                                        airport_transfer = st.number_input("Airport to Venue Transfer ($)", value=50)
                                    
                                    st.write("### Major Cities Flight Costs")
                                    cities_col1, cities_col2 = st.columns(2)
                                    
                                    with cities_col1:
                                        city1 = st.text_input("City 1", value="Los Angeles")
                                        cost1 = st.number_input("Cost from " + city1, value=400)
                                        
                                        city2 = st.text_input("City 2", value="Chicago") 
                                        cost2 = st.number_input("Cost from " + city2, value=250)
                                        
                                        city3 = st.text_input("City 3", value="Miami")
                                        cost3 = st.number_input("Cost from " + city3, value=300)
                                    
                                    with cities_col2:
                                        city4 = st.text_input("City 4", value="San Francisco")
                                        cost4 = st.number_input("Cost from " + city4, value=450)
                                        
                                        city5 = st.text_input("City 5", value="Dallas")
                                        cost5 = st.number_input("Cost from " + city5, value=275)
                                        
                                        city6 = st.text_input("City 6", value="Boston")
                                        cost6 = st.number_input("Cost from " + city6, value=200)
                                    
                                    flight_info = st.text_area("Additional Flight Information", 
                                                             value="Flights to JFK typically have more ground transportation options. LGA is closest to the venue but has fewer international flights.")
                                
                                elif transportation_method == "Train":
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        train_cities_data = {
                                            "Boston": 80,
                                            "Philadelphia": 50,
                                            "Washington DC": 120,
                                            "Albany": 65
                                        }
                                        
                                        for city, cost in train_cities_data.items():
                                            city_input = st.text_input(f"City: {city}", value=city)
                                            cost_input = st.number_input(f"Cost from {city}", value=cost)
                                    
                                    with col2:
                                        station_transfer = st.number_input("Station to Venue Transfer ($)", value=20)
                                        train_frequency = st.text_input("Train Frequency", value="Hourly departures")
                                        train_duration = st.text_input("Average Journey Time", value="Varies by city (1-4 hours)")
                                
                                elif transportation_method == "Bus":
                                    bus_cities_data = {
                                        "Boston": 45,
                                        "Philadelphia": 30,
                                        "Washington DC": 60,
                                        "Albany": 40
                                    }
                                    
                                    for city, cost in bus_cities_data.items():
                                        col1, col2 = st.columns(2)
                                        with col1:
                                            city_input = st.text_input(f"Bus from {city}", value=city)
                                        with col2:
                                            cost_input = st.number_input(f"{city} Cost ($)", value=cost)
                                    
                                    station_transfer = st.number_input("Bus Station to Venue Transfer ($)", value=15)
                                    shuttle_service = st.checkbox("Offer shuttle service from bus station", value=True)
                                    if shuttle_service:
                                        shuttle_cost = st.number_input("Shuttle Cost ($ per person)", value=10)
                                
                                elif transportation_method == "Car":
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        gas_price = st.number_input("Average Gas Price ($ per gallon)", value=3.50)
                                        avg_mpg = st.number_input("Average MPG", value=25.0)
                                    with col2:
                                        toll_estimate = st.number_input("Estimated Tolls ($)", value=15.0)
                                        parking_cost = st.number_input("Daily Parking Cost ($)", value=20.0)
                                    
                                    major_routes = st.text_area("Major Routes to Venue", 
                                                              value="- From North: I-95 South, exit 7A\n- From South: I-95 North, exit 7B\n- From East: I-80 West, exit 62\n- From West: I-80 East, exit 62")
                                
                                submit_transport = st.form_submit_button("Save Transportation Information")
                                if submit_transport:
                                    st.success("Transportation information saved!")
                                    # Update venue details with new transportation information
                                    venue_details["transportation"]["airport"] = airport
                                    venue_details["transportation"]["train_station"] = train_station
                                    venue_details["transportation"]["bus_terminal"] = bus_terminal
                                    venue_details["parking_available"] = parking
                                    if parking:
                                        venue_details["parking_fee"] = parking_fee
                                    venue_details["public_transport"] = public_transport
                                    
                                    # In a real app, this would save to a database

                        # New Google Maps tab
                        with venue_tabs[2]:
                            st.write("### Google Maps Integration")
                            
                            # Set Google Maps API key
                            google_maps_api_key = "AIzaSyAEkTgJxl2qiGvpkyrW4e7Ns9UXck6uzok"
                            
                            # Google Maps embed
                            st.write("#### Map View")
                            # Generate the maps URL
                            maps_url = f"https://maps.google.com/?q={lat},{lng}"
                            venue_details["google_maps_url"] = maps_url
                            
                            # Display embed with the actual API key
                            st.markdown("#### Google Maps Preview")
                            maps_embed_html = get_google_maps_embed_html(lat, lng, google_maps_api_key)
                            st.components.v1.html(maps_embed_html, height=450)
                            
                            # Link to open in Google Maps
                            st.markdown(f"[Open in Google Maps]({maps_url})")
                            
                            # Directions section
                            st.write("#### Get Directions")
                            st.write("Add this widget to your event page to allow attendees to get directions from their location.")
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                start_point = st.text_input("Starting Point", "Enter your location")
                            with col2:
                                transport_mode = st.selectbox("Travel Mode", ["Driving", "Walking", "Bicycling", "Transit"])
                            
                            directions_url = f"https://www.google.com/maps/dir/?api=1&destination={lat},{lng}&travelmode={transport_mode.lower()}"
                            
                            if st.button("Get Directions"):
                                st.markdown(f"[View Directions on Google Maps]({directions_url})")
                                # Display the directions using Google's Directions API
                                if start_point and start_point != "Enter your location":
                                    try:
                                        # This would usually make an API call, but we'll simulate it
                                        st.info(f"Directions from '{start_point}' to the venue using {transport_mode.lower()} mode would be displayed here.")
                                        
                                        # Provide a static directions map as example
                                        directions_map = folium.Map(location=[lat, lng], zoom_start=12)
                                        
                                        # Add markers for start and end
                                        folium.Marker(
                                            [lat + 0.02, lng + 0.02],  # Simulate a starting position
                                            popup="Starting Point",
                                            tooltip="Starting Point",
                                            icon=folium.Icon(color="green", icon="play")
                                        ).add_to(directions_map)
                                        
                                        folium.Marker(
                                            [lat, lng],
                                            popup="Destination",
                                            tooltip="Event Venue",
                                            icon=folium.Icon(color="red", icon="flag")
                                        ).add_to(directions_map)
                                        
                                        # Add a line between them to simulate the route
                                        folium.PolyLine(
                                            locations=[[lat + 0.02, lng + 0.02], [lat + 0.01, lng + 0.01], [lat, lng]],
                                            color='blue',
                                            weight=5,
                                            tooltip="Suggested Route"
                                        ).add_to(directions_map)
                                        
                                        st.write("#### Route Preview")
                                        folium_static(directions_map)
                                        
                                    except Exception as e:
                                        st.error(f"Error generating directions: {e}")
                                else:
                                    st.warning("Please enter a starting location to get directions.")
                            
                            # Code for developers to integrate
                            st.write("#### Integration Code")
                            st.write("Use this code to embed the directions feature in your event website:")
                            
                            embed_code = f"""
                            <a href="https://www.google.com/maps/dir/?api=1&destination={lat},{lng}" 
                               target="_blank" rel="noopener noreferrer">
                              Get Directions to {venue_name}
                            </a>
                            
                            <!-- To embed a map with API key -->
                            <iframe 
                                width="100%" 
                                height="450" 
                                style="border:0" 
                                loading="lazy" 
                                allowfullscreen 
                                src="https://www.google.com/maps/embed/v1/place?key=YOUR_API_KEY&q={lat},{lng}">
                            </iframe>
                            """
                            
                            st.code(embed_code, language="html")
                        
                        with venue_tabs[3]:
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.write("#### Hotels")
                                hotels = st.text_area(
                                    "Nearby Hotels (one per line with distance)",
                                    value="\n".join(venue_details["nearby_hotels"]),
                                    height=150
                                )
                                
                                st.write("#### Attractions")
                                attractions = st.text_area(
                                    "Nearby Attractions",
                                    value="\n".join(venue_details["nearby_attractions"]),
                                    height=150
                                )
                            
                            with col2:
                                st.write("#### Restaurants")
                                restaurants = st.text_area(
                                    "Nearby Restaurants",
                                    value="\n".join(venue_details["nearby_restaurants"]),
                                    height=150
                                )
                                
                                st.write("#### Other Amenities")
                                other_amenities = st.text_area(
                                    "Other Nearby Amenities",
                                    value="ATMs\nPharmacy\nConvenience Store",
                                    height=150
                                )
                            
                            if st.button("Save Amenities Information"):
                                st.success("Nearby amenities information saved!")
                                # In a real app, this would save to a database
                        
                        with venue_tabs[4]:
                            st.write("### Accessibility Information")
                            
                            accessibility = st.text_area(
                                "Accessibility Features",
                                value=venue_details["accessibility"],
                                height=150,
                                help="Describe accessibility features of the venue, such as wheelchair access, elevators, etc."
                            )
                            
                            special_accommodations = st.text_area(
                                "Special Accommodations Available",
                                value="Hearing loop system\nSign language interpreters (on request)\nAllergy-friendly meal options",
                                height=150
                            )
                            
                            if st.button("Save Accessibility Information"):
                                venue_details["accessibility"] = accessibility
                                st.success("Accessibility information saved!")
                                # In a real app, this would save to a database
                        
                        # Button to save all venue information
                        if st.button("Save All Venue Details", type="primary"):
                            # Update venue details in session state
                            venue_details["address"] = venue_address
                            venue_details["coordinates"] = {"lat": lat, "lng": lng}
                            
                            # Update venue name and other details in the event
                            for i, event in enumerate(events):
                                if event['id'] == event_id:
                                    events[i]['venue'] = venue_name
                                    # Add or update timing
                                    events[i]['event_date'] = event_date.strftime("%Y-%m-%d")
                                    events[i]['doors_open'] = doors_open.strftime("%H:%M")
                                    events[i]['event_start'] = event_start.strftime("%H:%M")
                                    events[i]['event_end'] = event_end.strftime("%H:%M")
                                    # Add venue contact
                                    events[i]['venue_contact'] = {
                                        "name": venue_contact_name,
                                        "email": venue_contact_email,
                                        "phone": venue_contact_phone,
                                        "website": venue_website
                                    }
                            
                            st.success("All venue details have been saved!")

                    # New Contracts tab
                    with event_tabs[4]:
                        st.write("### Event Contracts and Agreements")
                        
                        # Initialize contracts in session state if not exists
                        contracts_key = f"event_contracts_{event_id}"
                        if contracts_key not in st.session_state:
                            st.session_state[contracts_key] = {
                                "venue_contract": {
                                    "status": "Signed",
                                    "signed_date": "2025-01-15",
                                    "signed_by": "John Manager",
                                    "terms": "Standard venue rental terms",
                                    "cost": "$5,000",
                                    "deposit_paid": "$1,000",
                                    "deposit_date": "2025-01-20"
                                },
                                "catering_contract": {
                                    "status": "Pending",
                                    "vendor": "Gourmet Caterers",
                                    "cost": "$35 per person",
                                    "contact": "chef@gourmetcaterers.com",
                                    "terms": "Final headcount due 7 days before event"
                                },
                                "equipment_rentals": {
                                    "status": "Not Started",
                                    "vendors": [],
                                    "estimated_cost": "$1,200"
                                },
                                "insurance": {
                                    "status": "Obtained",
                                    "provider": "EventShield Insurance",
                                    "policy_number": "EVT-12345-2025",
                                    "coverage": "$2,000,000",
                                    "expiration": "2025-12-31"
                                }
                            }
                        
                        contracts = st.session_state[contracts_key]
                        
                        # Create tabs for different contracts
                        contract_tabs = st.tabs(["Venue Contract", "Catering", "Equipment Rentals", "Insurance", "Other Agreements"])
                        
                        with contract_tabs[0]:
                            st.write("### Venue Contract Details")
                            
                            venue_contract = contracts["venue_contract"]
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                venue_contract_status = st.selectbox("Contract Status", ["Not Started", "Negotiating", "Pending", "Signed", "Cancelled"], index=3)
                                venue_contract_signed_date = st.date_input("Date Signed", value=datetime.strptime(venue_contract["signed_date"], "%Y-%m-%d"))
                                venue_contract_signatory = st.text_input("Signed By", value=venue_contract["signed_by"])
                            
                            with col2:
                                venue_contract_cost = st.text_input("Contract Amount", value=venue_contract["cost"])
                                venue_deposit = st.text_input("Deposit Amount", value=venue_contract["deposit_paid"])
                                venue_deposit_date = st.date_input("Deposit Paid Date", value=datetime.strptime(venue_contract["deposit_date"], "%Y-%m-%d"))
                            
                            venue_contract_terms = st.text_area("Contract Terms", value=venue_contract["terms"], height=150)
                            
                            st.subheader("Attached Documents")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.file_uploader("Upload Contract", type=["pdf", "docx", "doc"], key="venue_contract_upload")
                            with col2:
                                st.file_uploader("Upload Invoice", type=["pdf", "docx", "doc"], key="venue_invoice_upload")
                            with col3:
                                st.file_uploader("Upload Floor Plan", type=["pdf", "jpg", "png"], key="venue_floor_plan_upload")
                            
                            if st.button("Save Venue Contract Information"):
                                # Update contract information in session state
                                contracts["venue_contract"]["status"] = venue_contract_status
                                contracts["venue_contract"]["signed_date"] = venue_contract_signed_date.strftime("%Y-%m-%d")
                                contracts["venue_contract"]["signed_by"] = venue_contract_signatory
                                contracts["venue_contract"]["terms"] = venue_contract_terms
                                contracts["venue_contract"]["cost"] = venue_contract_cost
                                contracts["venue_contract"]["deposit_paid"] = venue_deposit
                                contracts["venue_contract"]["deposit_date"] = venue_deposit_date.strftime("%Y-%m-%d")
                                
                                st.success("Venue contract information saved!")
                        
                        with contract_tabs[1]:
                            st.write("### Catering Contract")
                            
                            catering_contract = contracts["catering_contract"]
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                catering_status = st.selectbox("Catering Status", ["Not Started", "Negotiating", "Pending", "Signed", "Cancelled"], index=2)
                                catering_vendor = st.text_input("Catering Vendor", value=catering_contract["vendor"])
                            
                            with col2:
                                catering_cost = st.text_input("Catering Cost", value=catering_contract["cost"])
                                catering_contact = st.text_input("Vendor Contact", value=catering_contract["contact"])
                            
                            catering_terms = st.text_area("Terms and Conditions", value=catering_contract["terms"], height=150)
                            
                            menu_options = st.multiselect("Menu Options", 
                                                       ["Continental Breakfast", "Full Breakfast", "Lunch Buffet", 
                                                        "Plated Lunch", "Dinner Buffet", "Plated Dinner", 
                                                        "Coffee Service", "Open Bar", "Cash Bar"],
                                                       default=["Lunch Buffet", "Coffee Service"])
                            
                            st.file_uploader("Upload Catering Contract", type=["pdf", "docx", "doc"], key="catering_contract_upload")
                            st.file_uploader("Upload Menu", type=["pdf", "docx", "doc"], key="menu_upload")
                            
                            if st.button("Save Catering Information"):
                                # Update catering information in session state
                                contracts["catering_contract"]["status"] = catering_status
                                contracts["catering_contract"]["vendor"] = catering_vendor
                                contracts["catering_contract"]["cost"] = catering_cost
                                contracts["catering_contract"]["contact"] = catering_contact
                                contracts["catering_contract"]["terms"] = catering_terms
                                
                                st.success("Catering information saved!")
                        
                        with contract_tabs[2]:
                            st.write("### Equipment Rentals")
                            
                            equipment_rentals = contracts["equipment_rentals"]
                            
                            rental_status = st.selectbox("Rental Status", ["Not Started", "In Progress", "Confirmed", "Cancelled"], index=0)
                            
                            st.write("#### Add Equipment Vendors")
                            
                            with st.form("add_equipment_vendor"):
                                col1, col2 = st.columns(2)
                                with col1:
                                    vendor_name = st.text_input("Vendor Name")
                                    vendor_contact = st.text_input("Contact Information")
                                
                                with col2:
                                    equipment_items = st.text_input("Equipment Items")
                                    rental_cost = st.text_input("Rental Cost")
                                
                                submit_vendor = st.form_submit_button("Add Vendor")
                                
                                if submit_vendor and vendor_name:
                                    if "vendors" not in contracts["equipment_rentals"]:
                                        contracts["equipment_rentals"]["vendors"] = []
                                    
                                    contracts["equipment_rentals"]["vendors"].append({
                                        "name": vendor_name,
                                        "contact": vendor_contact,
                                        "items": equipment_items,
                                        "cost": rental_cost
                                    })
                                    
                                    st.success(f"Added vendor: {vendor_name}")
                            
                            # Display existing vendors
                            if "vendors" in contracts["equipment_rentals"] and contracts["equipment_rentals"]["vendors"]:
                                st.write("#### Equipment Vendors")
                                for i, vendor in enumerate(contracts["equipment_rentals"]["vendors"]):
                                    st.write(f"**{vendor['name']}**")
                                    st.write(f"Contact: {vendor['contact']}")
                                    st.write(f"Items: {vendor['items']}")
                                    st.write(f"Cost: {vendor['cost']}")
                                    st.write("---")
                            
                            total_equipment_cost = st.text_input("Total Estimated Equipment Cost", value=equipment_rentals["estimated_cost"])
                            
                            if st.button("Save Equipment Rental Information"):
                                contracts["equipment_rentals"]["status"] = rental_status
                                contracts["equipment_rentals"]["estimated_cost"] = total_equipment_cost
                                st.success("Equipment rental information saved!")
                        
                        with contract_tabs[3]:
                            st.write("### Event Insurance")
                            
                            insurance = contracts["insurance"]
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                insurance_status = st.selectbox("Insurance Status", ["Not Started", "In Progress", "Obtained", "Not Required"], index=2)
                                insurance_provider = st.text_input("Insurance Provider", value=insurance["provider"])
                                insurance_policy = st.text_input("Policy Number", value=insurance["policy_number"])
                            
                            with col2:
                                insurance_coverage = st.text_input("Coverage Amount", value=insurance["coverage"])
                                insurance_expiration = st.date_input("Expiration Date", value=datetime.strptime(insurance["expiration"], "%Y-%m-%d"))
                            
                            insurance_types = st.multiselect("Types of Coverage", 
                                                          ["General Liability", "Cancellation", "Property Damage", 
                                                           "Personal Injury", "Alcohol Liability", "Weather Coverage"],
                                                          default=["General Liability", "Cancellation"])
                            
                            st.file_uploader("Upload Insurance Certificate", type=["pdf", "docx", "doc"], key="insurance_upload")
                            
                            if st.button("Save Insurance Information"):
                                contracts["insurance"]["status"] = insurance_status
                                contracts["insurance"]["provider"] = insurance_provider
                                contracts["insurance"]["policy_number"] = insurance_policy
                                contracts["insurance"]["coverage"] = insurance_coverage
                                contracts["insurance"]["expiration"] = insurance_expiration.strftime("%Y-%m-%d")
                                
                                st.success("Insurance information saved!")
                        
                        with contract_tabs[4]:
                            st.write("### Other Agreements")
                            
                            # Add any additional agreements
                            agreement_types = st.multiselect("Additional Agreements", 
                                                          ["Speaker Agreements", "Performer Contracts", "Sponsorship Agreements", 
                                                           "Exhibitor Agreements", "Photography/Videography", "Security Services",
                                                           "Staffing Agreements", "Transportation Services"],
                                                          default=[])
                            
                            for agreement_type in agreement_types:
                                st.write(f"#### {agreement_type}")
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.text_input(f"{agreement_type} Provider", key=f"provider_{agreement_type}")
                                    st.text_input(f"{agreement_type} Contact", key=f"contact_{agreement_type}")
                                
                                with col2:
                                    st.text_input(f"{agreement_type} Cost", key=f"cost_{agreement_type}")
                                    st.selectbox(f"Status", ["Not Started", "In Progress", "Confirmed", "Cancelled"], key=f"status_{agreement_type}")
                                
                                st.file_uploader(f"Upload {agreement_type} Document", type=["pdf", "docx", "doc"], key=f"upload_{agreement_type}")
                                st.write("---")
                            
                            other_notes = st.text_area("Additional Notes", height=150)
                            
                            if st.button("Save Other Agreements"):
                                st.success("Other agreement information saved!")

                    with event_tabs[5]:
                        st.write("### Event Schedule")
                        
                        # Create a form for editing the event schedule
                        with st.form("edit_schedule_form"):
                            schedule = st.text_area("Event Schedule", value="09:00 - 10:00: Registration and Welcome\n10:00 - 12:00: Morning Sessions\n12:00 - 13:00: Lunch\n13:00 - 16:30: Afternoon Sessions\n16:30 - 17:00: Closing Remarks")
                            
                            submitted = st.form_submit_button("Save Schedule")
                            if submitted:
                                st.success("Event schedule updated successfully!")
                                # In a real app, this would update the database
                                # For now, we'll just show a success message
                    
                    with event_tabs[6]:
                        st.write("### Event Tasks")
                        
                        # Create a form for managing event tasks
                        with st.form("manage_tasks_form"):
                            tasks = st.text_area("Event Tasks", value="Task 1: Set up venue\nTask 2: Arrange catering\nTask 3: Prepare materials\nTask 4: Coordinate with speakers\nTask 5: Manage registration")
                            
                            submitted = st.form_submit_button("Save Tasks")
                            if submitted:
                                st.success("Event tasks updated successfully!")
                                # In a real app, this would update the database
                                # For now, we'll just show a success message
                    
                    with event_tabs[7]:
                        st.write("### Event Staff")
                        
                        # Create a form for managing event staff
                        with st.form("manage_staff_form"):
                            staff = st.text_area("Event Staff", value="Staff 1: John Doe (Coordinator)\nStaff 2: Jane Smith (Catering)\nStaff 3: Michael Brown (Technical Support)\nStaff 4: Sarah Johnson (Registration)\nStaff 5: Emily Davis (Logistics)")
                            
                            submitted = st.form_submit_button("Save Staff")
                            if submitted:
                                st.success("Event staff updated successfully!")
                                # In a real app, this would update the database
                                # For now, we'll just show a success message
                    
    # Attendee Dashboard
    elif st.session_state.current_user_type == "attendee":
        tabs = st.tabs(["Upcoming Events", "My Registrations", "Recommended Events", "Profile Settings"])
        
        with tabs[0]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Discover Events")
            
            # Search and filter
            col1, col2, col3 = st.columns(3)
            with col1:
                search_term = st.text_input("Search Events", placeholder="Enter keywords...")
            with col2:
                event_category = st.selectbox("Category", ["All Categories", "Business", "Technology", "Arts", "Education", "Health", "Sports"])
            with col3:
                event_date_range = st.selectbox("Date Range", ["All Dates", "This Week", "This Month", "Next 3 Months"])
            
            # Mock events data
            upcoming_events = [
                {"id": 301, "name": "Tech Innovation Summit", "date": "2025-05-20", "location": "Digital Convention Center", "category": "Technology", "price": "$45", "rating": 4.8},
                {"id": 302, "name": "Business Networking Mixer", "date": "2025-05-15", "location": "Downtown Hotel", "category": "Business", "price": "Free", "rating": 4.5},
                {"id": 303, "name": "Health & Wellness Expo", "date": "2025-06-10", "location": "Community Center", "category": "Health", "price": "$15", "rating": 4.7},
                {"id": 304, "name": "Art Festival", "date": "2025-07-01", "location": "City Park", "category": "Arts", "price": "$10", "rating": 4.9}
            ]
            
            for event in upcoming_events:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"### {event['name']}")
                    st.write(f"**Date:** {event['date']} | **Location:** {event['location']}")
                    st.write(f"**Category:** {event['category']} | **Rating:** ⭐ {event['rating']}")
                with col2:
                    st.write("")
                    st.write("")
                    st.write(f"**Price:** {event['price']}")
                with col3:
                    st.write("")
                    st.write("")
                    if st.button("Register", key=f"reg_{event['id']}"):
                        st.session_state.registered_events = st.session_state.get('registered_events', []) + [event['id']]
                        st.success(f"Registered for {event['name']}!")
                        time.sleep(1)
                        st.rerun()
                st.divider()
            st.markdown('</div>', unsafe_allow_html=True)
            
        with tabs[1]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("My Event Registrations")
            
            # Get registered events
            registered_ids = st.session_state.get('registered_events', [])
            if not registered_ids:
                st.info("You haven't registered for any events yet.")
            else:
                registered_events = [e for e in upcoming_events if e['id'] in registered_ids]
                
                for event in registered_events:
                    # Create a nice looking event card
                    st.markdown(f"""
                    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; margin-bottom: 20px; border-left: 5px solid #1E88E5;">
                        <h2 style="color: #1E88E5;">{event['name']}</h2>
                        <p><strong>Date:</strong> {event['date']} | <strong>Location:</strong> {event['location']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2 = st.columns([3, 2])
                    
                    with col1:
                        # Generate ticket ID
                        ticket_id = f"{random.randint(10000, 99999)}"
                        
                        # Create ticket image
                        ticket_image = create_ticket_image(event, ticket_id)
                        
                        # Display ticket
                        st.image(ticket_image, caption="Your Event Ticket")
                        
                        # Provide download links
                        st.markdown(get_image_download_link(ticket_image, f"eventflow_ticket_{event['id']}.png", 
                                                          "📥 Download Ticket Image"), unsafe_allow_html=True)
                        
                        # Also provide a text version for backup
                        text_ticket = f"""EventFlow AI Ticket
Event: {event['name']}
Date: {event['date']}
Time: 09:00 AM - 05:00 PM
Location: {event['location']}
Ticket ID: EVENTFLOW-{event['id']}-{ticket_id}
"""
                        st.download_button(
                            "📄 Download Text Ticket (Backup)",
                            text_ticket,
                            f"ticket_{event['id']}.txt"
                        )
                    
                    with col2:
                        st.subheader("Quick Actions")
                        
                        if st.button("🗓️ Add to Calendar", key=f"calendar_{event['id']}"):
                            st.success("Calendar invite would be generated in a real application.")
                        
                        if st.button("❌ Cancel Registration", key=f"cancel_{event['id']}"):
                            confirm = st.checkbox(f"Confirm cancellation for {event['name']}", key=f"confirm_{event['id']}")
                            if confirm and st.button("Confirm", key=f"confirm_button_{event['id']}"):
                                st.session_state.registered_events = [e for e in st.session_state.registered_events if e != event['id']]
                                st.warning(f"Registration for {event['name']} cancelled.")
                                time.sleep(1)
                                st.rerun()
                        
                        st.subheader("Location")
                        # Set default coordinates for the event venue
                        event_lat = 40.7128  # Default to NYC coordinates
                        event_lng = -74.0060
                        
                        # Create a static map using folium
                        venue_map = create_static_map(event_lat, event_lng)
                        folium_static(venue_map, width=350, height=250)
                                                
                        # Link to open in Google Maps
                        st.markdown(f"[📍 Open in Google Maps](https://maps.google.com/?q={event_lat},{event_lng})")
                    
                    # Enhanced "Event Details & Transportation" expander
                    with st.expander("📋 Event Details & Transportation"):
                        details_tabs = st.tabs(["Event Info", "Map & Directions", "Transportation Options", "Venue Details"])
                        
                        with details_tabs[0]:
                            st.write("### Event Information")
                            st.write(f"**Date:** {event['date']}")
                            st.write(f"**Time:** 09:00 AM - 05:00 PM")
                            st.write(f"**Category:** {event['category']}")
                            st.write(f"**Price:** {event['price']}")
                            
                            st.write("#### Event Schedule")
                            st.write("09:00 - 10:00: Registration and Welcome")
                            st.write("10:00 - 12:00: Morning Sessions")
                            st.write("12:00 - 13:00: Lunch")
                            st.write("13:00 - 16:30: Afternoon Sessions")
                            st.write("16:30 - 17:00: Closing Remarks")
                            
                            st.write("#### What to Bring")
                            st.write("• Ticket (digital or printed)")
                            st.write("• ID")
                            st.write("• Business cards (for networking)")
                            
                        with details_tabs[1]:
                            st.write("### Interactive Map")
                            
                            # Create a more detailed map with nearby points of interest
                            detailed_map = folium.Map(location=[event_lat, event_lng], zoom_start=14)
                            
                            # Add the main venue marker
                            folium.Marker(
                                [event_lat, event_lng],
                                popup=f"<b>{event['name']}</b><br>{event['location']}",
                                tooltip="Event Venue",
                                icon=folium.Icon(color="red", icon="star")
                            ).add_to(detailed_map)
                            
                            # Add markers for nearby places (hardcoded for demo)
                            nearby_places = [
                                {"name": "Nearby Hotel", "lat": event_lat + 0.007, "lng": event_lng + 0.005, "type": "hotel"},
                                {"name": "Restaurant", "lat": event_lat - 0.003, "lng": event_lng + 0.003, "type": "restaurant"},
                                {"name": "Parking Garage", "lat": event_lat + 0.002, "lng": event_lng - 0.002, "type": "parking"},
                                {"name": "Subway Station", "lat": event_lat - 0.005, "lng": event_lng - 0.004, "type": "subway"}
                            ]
                            
                            # Add icons for each type of place
                            icons = {
                                "hotel": "home",
                                "restaurant": "cutlery",
                                "parking": "car",
                                "subway": "subway"
                            }
                            
                            # Add the nearby places to the map
                            for place in nearby_places:
                                folium.Marker(
                                    [place["lat"], place["lng"]],
                                    popup=place["name"],
                                    tooltip=place["name"],
                                    icon=folium.Icon(color="blue", icon=icons.get(place["type"], "info-sign"))
                                ).add_to(detailed_map)
                            
                            # Add a circle showing walkable distance (500m radius)
                            folium.Circle(
                                radius=500,
                                location=[event_lat, event_lng],
                                popup="5 minute walk",
                                color="#3186cc",
                                fill=True,
                                fill_opacity=0.2
                            ).add_to(detailed_map)
                            
                            # Display the map
                            folium_static(detailed_map, width=700, height=500)
                            
                            # Get directions section with improved UI
                            st.write("### Get Directions")
                            st.markdown("""
                            <div style="background-color: #e8f4f8; padding: 15px; border-radius: 5px;">
                                <h4 style="margin-top: 0;">Find Your Way to the Event</h4>
                                <p>Enter your starting location and preferred mode of transportation to get directions.</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                user_location = st.text_input("Your Location", placeholder="Enter your address", key=f"location_{event['id']}")
                            with col2:
                                travel_mode = st.selectbox("Travel Method", ["Driving", "Walking", "Transit", "Bicycling"], key=f"mode_{event['id']}")
                            
                            directions_url = f"https://www.google.com/maps/dir/?api=1&destination={event_lat},{event_lng}&travelmode={travel_mode.lower()}"
                            
                            if st.button("Get Directions", key=f"directions_{event['id']}"):
                                st.markdown(f"""
                                <a href="{directions_url}" target="_blank" style="display: inline-block; background-color: #1E88E5; color: white; padding: 8px 16px; text-decoration: none; border-radius: 5px; margin-top: 10px;">
                                    <span style="vertical-align: middle;">Open Directions in Google Maps</span>
                                </a>
                                """, unsafe_allow_html=True)
                                
                                # Show estimated travel time based on mode (simulated data)
                                travel_times = {
                                    "Driving": "25-35 minutes",
                                    "Walking": "45-60 minutes",
                                    "Transit": "30-40 minutes",
                                    "Bicycling": "20-30 minutes"
                                }
                                
                                st.info(f"Estimated travel time from your location: {travel_times.get(travel_mode, 'Unknown')}")

                        with details_tabs[2]:
                            st.write("### Getting to the Venue")
                            
                            # Transportation options
                            transport_option = st.selectbox(
                                "How would you like to get to the event?",
                                ["By Air", "By Train", "By Bus", "By Car", "Local Transport"],
                                key=f"transport_{event['id']}"
                            )
                            
                            if transport_option == "By Air":
                                st.write("#### Nearest Airports")
                                
                                airports_df = pd.DataFrame([
                                    {"Airport": "International Airport (JFK)", "Distance": "15 miles", "Travel Time": "30-45 min", "Average Taxi Cost": "$45-60"},
                                    {"Airport": "Regional Airport (LGA)", "Distance": "8 miles", "Travel Time": "20-30 min", "Average Taxi Cost": "$30-40"},
                                    {"Airport": "Newark Liberty (EWR)", "Distance": "18 miles", "Travel Time": "35-50 min", "Average Taxi Cost": "$50-70"}
                                ])
                                
                                st.dataframe(airports_df)
                                
                                st.write("#### Getting from the Airport")
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("##### Public Transportation")
                                    st.write("• Train: AirTrain to Jamaica Station, then subway ($10.50)")
                                    st.write("• Bus: Q10 to Kew Gardens, then subway ($2.75)")
                                    st.write("• Estimated time: 60-90 minutes")
                                
                                with col2:
                                    st.write("##### Private Options")
                                    st.write("• Taxi: Yellow cab from designated stands ($45-60)")
                                    st.write("• Rideshare: Uber/Lyft available ($35-70)")
                                    st.write("• Shuttle Service: SuperShuttle ($25 per person)")
                                
                                # Flight search widget
                                st.write("#### Find Flights")
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    from_city = st.selectbox(
                                        "From", 
                                        ["New York", "Los Angeles", "Chicago", "Miami", "San Francisco", "Dallas", "Other"],
                                        key=f"from_city_{event['id']}"
                                    )
                                with col2:
                                    depart_date = st.date_input("Departure Date", value=datetime.strptime(event['date'], "%Y-%m-%d") - pd.Timedelta(days=1), key=f"depart_{event['id']}")
                                with col3:
                                    return_date = st.date_input("Return Date", value=datetime.strptime(event['date'], "%Y-%m-%d") + pd.Timedelta(days=1), key=f"return_{event['id']}")
                                
                                if st.button("Search Flights", key=f"search_flights_{event['id']}"):
                                    # In a real app, this would link to a flight search API
                                    st.info("In a real application, this would connect to a flight search API to find options.")
                                    
                                    # Display sample flight results
                                    flight_results = pd.DataFrame([
                                        {"Airline": "Delta", "From": from_city, "To": "JFK", "Departure": "7:00 AM", "Arrival": "10:15 AM", "Price": "$350"},
                                        {"Airline": "American", "From": from_city, "To": "LGA", "Departure": "9:30 AM", "Arrival": "12:45 PM", "Price": "$310"},
                                        {"Airline": "United", "From": from_city, "To": "EWR", "Departure": "11:00 AM", "Arrival": "2:25 PM", "Price": "$375"}
                                    ])
                                    
                                    st.dataframe(flight_results)
                            
                            elif transport_option == "By Train":
                                st.write("#### Train Information")
                                
                                st.write("**Nearest station:** Central Station (3 miles from venue)")
                                
                                train_df = pd.DataFrame([
                                    {"Origin": "Boston", "Duration": "4 hours", "Frequency": "Hourly", "Average Cost": "$80-120"},
                                    {"Origin": "Philadelphia", "Duration": "1.5 hours", "Frequency": "Every 30 min", "Average Cost": "$45-65"},
                                    {"Origin": "Washington DC", "Duration": "3.5 hours", "Frequency": "Hourly", "Average Cost": "$100-150"},
                                    {"Origin": "Albany", "Duration": "2.5 hours", "Frequency": "Every 2 hours", "Average Cost": "$55-85"}
                                ])
                                
                                st.dataframe(train_df)
                                
                                st.write("#### Getting from the Train Station")
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write("##### Public Transportation")
                                    st.write("• Subway: Lines A, C, E ($2.75)")
                                    st.write("• Bus: M34 crosstown bus ($2.75)")
                                    st.write("• Estimated time: 20-30 minutes")
                                
                                with col2:
                                    st.write("##### Other Options")
                                    st.write("• Taxi: Available at taxi stand ($15-20)")
                                    st.write("• Rideshare: Uber/Lyft pickup zones available ($12-18)")
                                    st.write("• Walking: 30-40 minutes (1.5 miles)")
                                
                                # Train ticket search
                                st.write("#### Find Train Tickets")
                                col1, col2 = st.columns(2)
                                with col1:
                                    train_origin = st.selectbox(
                                        "From", 
                                        ["Boston", "Philadelphia", "Washington DC", "Albany", "Other"],
                                        key=f"train_origin_{event['id']}"
                                    )
                                with col2:
                                    train_date = st.date_input("Travel Date", value=datetime.strptime(event['date'], "%Y-%m-%d"), key=f"train_date_{event['id']}")
                                
                                if st.button("Find Trains", key=f"find_trains_{event['id']}"):
                                    # Sample train results
                                    train_results = pd.DataFrame([
                                        {"Service": "Amtrak Acela", "Departure": "7:05 AM", "Arrival": "8:35 AM", "Duration": "1h 30m", "Price": "$120"},
                                        {"Service": "Amtrak Regional", "Departure": "8:30 AM", "Arrival": "10:20 AM", "Duration": "1h 50m", "Price": "$65"},
                                        {"Service": "Amtrak Regional", "Departure": "10:05 AM", "Arrival": "11:50 AM", "Duration": "1h 45m", "Price": "$65"}
                                    ])
                                    
                                    st.dataframe(train_results)
                            
                            elif transport_option == "By Bus":
                                st.write("#### Bus Information")
                                st.write("Nearest terminal: City Bus Terminal (1 mile from venue)")
                                
                                bus_df = pd.DataFrame([
                                    {"Origin": "Boston", "Duration": "4.5 hours", "Frequency": "Every 2 hours", "Average Cost": "$35-55"},
                                    {"Origin": "Philadelphia", "Duration": "2 hours", "Frequency": "Hourly", "Average Cost": "$20-30"},
                                    {"Origin": "Washington DC", "Duration": "4 hours", "Frequency": "Every 2 hours", "Average Cost": "$40-60"},
                                    {"Origin": "Albany", "Duration": "3 hours", "Frequency": "4 times daily", "Average Cost": "$30-45"}
                                ])
                                
                                st.dataframe(bus_df)
                                
                                # Getting from bus terminal
                                st.write("#### Getting from the Bus Terminal")
                                st.write("• Walking distance to venue: 20 minutes")
                                st.write("• Taxi from terminal to venue: $10-15")
                                st.write("• Local bus: Routes 102, 104 stop near the venue ($2.75)")
                                
                                # Bus ticket search
                                st.write("#### Find Bus Tickets")
                                col1, col2 = st.columns(2)
                                with col1:
                                    bus_origin = st.selectbox(
                                        "From", 
                                        ["Boston", "Philadelphia", "Washington DC", "Albany", "Other"],
                                        key=f"bus_origin_{event['id']}"
                                    )
                                with col2:
                                    bus_date = st.date_input("Travel Date", value=datetime.strptime(event['date'], "%Y-%m-%d"), key=f"bus_date_{event['id']}")
                                
                                if st.button("Find Buses", key=f"find_buses_{event['id']}"):
                                    # Sample bus results
                                    bus_results = pd.DataFrame([
                                        {"Carrier": "Greyhound", "Departure": "6:30 AM", "Arrival": "8:30 AM", "Duration": "2h 00m", "Price": "$25"},
                                        {"Carrier": "Peter Pan", "Departure": "7:45 AM", "Arrival": "9:50 AM", "Duration": "2h 05m", "Price": "$28"},
                                        {"Carrier": "MegaBus", "Departure": "8:15 AM", "Arrival": "10:00 AM", "Duration": "1h 45m", "Price": "$22"}
                                    ])
                                    
                                    st.dataframe(bus_results)
                            
                            elif transport_option == "By Car":
                                st.write("#### Driving Information")
                                
                                st.write("**Address for GPS:** 123 Event Street, City, Country")
                                
                                st.write("#### Major Routes")
                                st.write("• From North: I-95 South, exit 7A")
                                st.write("• From South: I-95 North, exit 7B")
                                st.write("• From East: I-80 West, exit 62")
                                st.write("• From West: I-80 East, exit 62")
                                
                                st.write("#### Parking Information")
                                st.write("• Venue Parking: $20 per day (limited availability)")
                                st.write("• Nearby Garage: 234 Park Street, $25 per day")
                                st.write("• Street Parking: Limited, 2-hour meters ($3.50/hour)")
                                
                                # Driving cost calculator
                                st.write("### Driving Cost Calculator")
                                col1, col2 = st.columns(2)
                                with col1:
                                    distance = st.number_input(
                                        "One-way distance (miles)",
                                        min_value=5,
                                        max_value=3000,
                                        value=150,
                                        key=f"distance_{event['id']}"
                                    )
                                    gas_price = st.number_input(
                                        "Gas price ($/gallon)",
                                        min_value=1.0,
                                        max_value=10.0,
                                        value=3.5,
                                        step=0.1,
                                        key=f"gas_{event['id']}"
                                    )
                                with col2:
                                    mpg = st.number_input(
                                        "Vehicle MPG",
                                        min_value=10.0,
                                        max_value=60.0,
                                        value=25.0,
                                        step=0.5,
                                        key=f"mpg_{event['id']}"
                                    )
                                    parking_days = st.number_input(
                                        "Parking days",
                                        min_value=1,
                                        max_value=10,
                                        value=1,
                                        key=f"parking_days_{event['id']}"
                                    )
                                
                                include_tolls = st.checkbox("Include estimated tolls ($15)", value=True, key=f"tolls_{event['id']}")
                                
                                # Calculate costs
                                gas_cost = (distance * 2 / mpg) * gas_price  # round trip
                                parking_cost = 20 * parking_days  # $20 per day
                                tolls_cost = 15 if include_tolls else 0
                                total_cost = gas_cost + parking_cost + tolls_cost
                                
                                # Display cost breakdown
                                st.write("#### Cost Breakdown")
                                cost_df = pd.DataFrame([
                                    {"Item": "Gas (round trip)", "Cost": f"${gas_cost:.2f}"},
                                    {"Item": "Parking", "Cost": f"${parking_cost:.2f}"},
                                    {"Item": "Tolls (estimated)", "Cost": f"${tolls_cost:.2f}"},
                                    {"Item": "Total", "Cost": f"${total_cost:.2f}"}
                                ])
                                
                                st.dataframe(cost_df)
                            
                            elif transport_option == "Local Transport":
                                st.write("#### Local Transportation Options")
                                
                                st.write("##### Subway/Metro")
                                st.write("• Nearest stations: Central Station (Lines A, C, E), City Hall (Lines 2, 3)")
                                st.write("• Fare: $2.75 per ride")
                                st.write("• Operating hours: 24 hours daily")
                                
                                st.write("##### Bus")
                                st.write("• Routes serving venue: M1, M2, M3, M4")
                                st.write("• Fare: $2.75 per ride")
                                st.write("• Buses run every 10-15 minutes")
                                
                                st.write("##### Taxi/Rideshare")
                                st.write("• Average taxi fare within downtown: $10-15")
                                st.write("• Dedicated rideshare pickup area at venue entrance")
                                
                                st.write("##### Bike Share")
                                st.write("• Nearest docking stations: 123 Main St, 456 Park Ave")
                                st.write("• Day pass: $12, Single ride: $3.50")
                                
                                # Day pass recommendation
                                st.info("💡 Tip: If you're planning to use public transportation multiple times, consider purchasing a day pass ($12) for unlimited rides.")
                        
                        with details_tabs[3]:
                            st.write("### Venue Information")
                            st.write("**Venue:** " + event['location'])
                            st.write("**Address:** 123 Event Street, City, Country")
                            
                            st.write("#### Facilities")
                            st.write("• WiFi available (Network: EventGuest, Password provided at check-in)")
                            st.write("• Wheelchair accessible entrances and restrooms")
                            st.write("• On-site catering and refreshments")
                            st.write("• Coat check available ($2 per item)")
                            st.write("• Charging stations throughout the venue")
                            
                            st.write("#### Nearby Accommodations")
                            
                            hotel_df = pd.DataFrame([
                                {"Hotel": "Grand Hotel", "Distance": "0.5 miles", "Price Range": "$$$", "Phone": "555-123-4567"},
                                {"Hotel": "City Lodge", "Distance": "1.2 miles", "Price Range": "$$", "Phone": "555-234-5678"},
                                {"Hotel": "Comfort Inn", "Distance": "2.0 miles", "Price Range": "$", "Phone": "555-345-6789"}
                            ])
                            
                            st.dataframe(hotel_df)
                            
                            # Special accommodation requests
                            st.write("#### Special Accommodation Requests")
                            special_requests = st.text_area("If you need any special accommodations, please specify here:", key=f"special_requests_{event['id']}")
                            
                            if st.button("Submit Request", key=f"submit_request_{event['id']}"):
                                if special_requests:
                                    st.success("Your accommodation request has been submitted. The event team will contact you shortly.")
                                else:
                                    st.info("No special requests submitted.")

        with tabs[2]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("Recommended For You")
            
            # Mock personalized recommendations
            recommendations = [
                {"id": 401, "name": "Startup Funding Workshop", "match": "95%", "date": "2025-06-05", "category": "Business"},
                {"id": 402, "name": "AI in Healthcare Conference", "match": "92%", "date": "2025-07-20", "category": "Technology/Health"},
                {"id": 403, "name": "Digital Marketing Masterclass", "match": "88%", "date": "2025-05-30", "category": "Business/Education"}
            ]
            
            for event in recommendations:
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"### {event['name']}")
                    st.write(f"**Date:** {event['date']} | **Category:** {event['category']}")
                with col2:
                    st.write("")
                    st.write(f"**Match:** {event['match']}")
                with col3:
                    st.write("")
                    if st.button("View Details", key=f"view_{event['id']}"):
                        st.info(f"Showing details for {event['name']}...")
                        # In a real app, this would show event details
                
                st.divider()
            
            st.write("### Why These Recommendations?")
            st.write("Based on your profile interests and past events, we've found these events that match your preferences.")
            st.write("Our AI analyzes event content, attendee feedback, and your personal preferences to suggest events you might enjoy.")
            
            # Preference refinement
            st.divider()
            st.write("### Refine Your Recommendations")
            
            pref_col1, pref_col2 = st.columns(2)
            with pref_col1:
                preferred_categories = st.multiselect(
                    "Event Categories of Interest",
                    ["Business", "Technology", "Arts", "Education", "Health", "Sports", "Food", "Entertainment"],
                    default=["Technology", "Business"]
                )
            with pref_col2:
                preferred_format = st.multiselect(
                    "Preferred Event Format",
                    ["In-person", "Virtual", "Hybrid"],
                    default=["In-person", "Hybrid"]
                )
                
            max_distance = st.slider("Maximum Travel Distance (miles)", 5, 100, 25)
            price_range = st.select_slider("Price Range", options=["Free", "$1-25", "$26-50", "$51-100", "$100+"], value=("Free", "$51-100"))
            
            if st.button("Update Preferences"):
                st.success("Preferences updated! Your recommendations will refresh soon.")
            st.markdown('</div>', unsafe_allow_html=True)
            
        with tabs[3]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.subheader("My Profile Settings")
            
            # Mock user profile data
            if 'user_profile' not in st.session_state:
                st.session_state.user_profile = {
                    "name": "Alex Johnson",
                    "email": "alex@example.com",
                    "location": "San Francisco, CA",
                    "bio": "Tech enthusiast and business professional interested in networking and learning opportunities.",
                    "preferences": {
                        "notifications": {
                            "email": True,
                            "sms": False,
                            "push": True
                        },
                        "privacy": {
                            "share_profile": "Only Event Organizers",
                            "display_attendance": True
                        },
                        "dietary": "No restrictions",
                        "accessibility": "None required"
                    }
                }
            
            profile = st.session_state.user_profile
            
            col1, col2 = st.columns([1, 3])
            with col1:
                # Profile picture placeholder
                st.image("https://via.placeholder.com/150?text=Profile", width=150)
                if st.button("Change Picture"):
                    st.info("In a real app, this would open a file upload dialog.")
            
            with col2:
                name = st.text_input("Full Name", value=profile["name"])
                email = st.text_input("Email", value=profile["email"])
                location = st.text_input("Location", value=profile["location"])
                bio = st.text_area("Bio", value=profile["bio"], height=100)
            
            st.divider()
            st.write("### Preferences")
            
            pref_tabs = st.tabs(["Notifications", "Privacy", "Accessibility & Dietary"])
            
            with pref_tabs[0]:
                email_notif = st.checkbox("Email Notifications", value=profile["preferences"]["notifications"]["email"])
                sms_notif = st.checkbox("SMS Notifications", value=profile["preferences"]["notifications"]["sms"])
                push_notif = st.checkbox("Push Notifications", value=profile["preferences"]["notifications"]["push"])
                
                st.write("#### Notification Types")
                event_updates = st.checkbox("Event Updates & Changes", value=True)
                reminders = st.checkbox("Event Reminders", value=True)
                new_events = st.checkbox("New Event Recommendations", value=True)
                surveys = st.checkbox("Post-Event Surveys", value=False)
            
            with pref_tabs[1]:
                share_profile = st.selectbox(
                    "Who can see my profile information?",
                    ["Everyone", "Only Event Organizers", "Only Events I'm Attending", "No One"],
                    index=1
                )
                
                display_attendance = st.checkbox("Show my attendance on public event pages", value=profile["preferences"]["privacy"]["display_attendance"])
                allow_photos = st.checkbox("I consent to appearing in event photos", value=True)
                
                st.write("#### Data Settings")
                if st.button("Download My Data"):
                    st.info("In a real app, this would prepare your data for download.")
                
                if st.button("Delete My Account"):
                    st.error("⚠️ This action cannot be undone!")
                    confirm_delete = st.checkbox("I understand this will permanently delete my account and all data")
                    if confirm_delete and st.button("Confirm Delete"):
                        st.warning("Account deletion request submitted.")
            
            with pref_tabs[2]:
                col1, col2 = st.columns(2)
                with col1:
                    dietary = st.selectbox(
                        "Dietary Preferences",
                        ["No restrictions", "Vegetarian", "Vegan", "Gluten-Free", "Halal", "Kosher", "Other"],
                        index=0
                    )
                    if dietary == "Other":
                        dietary_other = st.text_input("Please specify dietary preferences")
                
                with col2:
                    accessibility = st.selectbox(
                        "Accessibility Requirements",
                        ["None required", "Wheelchair Access", "Hearing Assistance", "Visual Assistance", "Other"],
                        index=0
                    )
                    if accessibility == "Other":
                        accessibility_other = st.text_input("Please specify accessibility requirements")
                
                language = st.selectbox("Preferred Language", ["English", "Spanish", "French", "German", "Chinese", "Japanese"], index=0)
            
            if st.button("Save Profile Changes", type="primary"):
                # Update profile in session state
                st.session_state.user_profile.update({
                    "name": name,
                    "email": email,
                    "location": location,
                    "bio": bio,
                    "preferences": {
                        "notifications": {
                            "email": email_notif,
                            "sms": sms_notif,
                            "push": push_notif
                        },
                        "privacy": {
                            "share_profile": share_profile,
                            "display_attendance": display_attendance
                        },
                        "dietary": dietary if dietary != "Other" else dietary_other,
                        "accessibility": accessibility if accessibility != "Other" else accessibility_other
                    }
                })
                st.success("Profile updated successfully!")
            st.markdown('</div>', unsafe_allow_html=True)

# About Tab
elif st.session_state.active_tab == "About":
    st.markdown('<div class="sub-header">About EventFlow AI</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.write("""
    ## AI-Powered Event Management
    
    EventFlow AI is a comprehensive platform designed to revolutionize how events are planned, organized, and experienced.
    
    Our platform uses artificial intelligence to streamline every aspect of event management, from initial planning to post-event analytics. 
    Whether you're organizing a corporate conference, a social gathering, or a large-scale public event, EventFlow AI provides the tools and insights you need.
    """)
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("### For Organizers")
        st.write("""
        - AI-powered venue recommendations
        - Smart budget management
        - Automated task assignments
        - Virtual venue previews
        - Real-time collaboration tools
        - Vendor marketplace
        """)
    
    with col2:
        st.write("### For Administrators")
        st.write("""
        - Streamlined approval processes
        - Resource allocation management
        - Comprehensive analytics
        - Security and compliance tools
        - Multi-event oversight
        - Risk assessment insights
        """)
    
    with col3:
        st.write("### For Attendees")
        st.write("""
        - Personalized event recommendations
        - Smart registration management
        - Interactive venue maps
        - Digital tickets and QR codes
        - Dietary and accessibility preferences
        - Transportation and lodging assistance
        """)
    
    st.divider()
    
    st.write("### Subscription Plans")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("#### Basic")
        st.write("Free")
        st.write("""
        - For occasional organizers
        - 1 event per year
        - Basic planning tools
        - Standard support
        """)
        st.button("Start Free", key="free_button")
    
    with col2:
        st.write("#### Standard")
        st.write("$29.99/month")
        st.write("""
        - For regular organizers
        - 2-5 events per year
        - Advanced AI features
        - Priority support
        - Budget management
        """)
        st.button("Try Standard", key="standard_button", type="primary")
    
    with col3:
        st.write("#### Premium")
        st.write("$99.99/month")
        st.write("""
        - For frequent organizers
        - Unlimited events
        - Full AI capabilities
        - 24/7 dedicated support
        - Advanced analytics
        - Custom integrations
        """)
        st.button("Go Premium", key="premium_button")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.write("### Our AI Technology")
    
    st.write("""
    EventFlow AI leverages cutting-edge artificial intelligence and machine learning technologies to transform event planning:
    
    - **Smart Recommendations**: Our AI analyzes thousands of venues, vendors, and resources to match your specific event needs.
    
    - **Budget Optimization**: Intelligent algorithms help allocate your budget effectively, prioritizing must-have elements while suggesting optional enhancements.
    
    - **Virtual Reality Previews**: Visualize your event space before making decisions, with accurate 3D renderings that show how your event will look.
    
    - **Natural Language Planning**: Simply describe your event vision, and our AI will generate comprehensive plans and suggestions.
    
    - **Predictive Analytics**: Anticipate potential issues before they arise with our predictive risk assessment tools.
    
    - **Personalized Attendee Experiences**: Each guest receives tailored recommendations, information, and assistance based on their preferences.
    """)
    
    st.divider()
    
    st.write("### Frequently Asked Questions")
    
    faq = {
        "How secure is my event data?": "We implement enterprise-grade security measures including encryption, regular security audits, and strict access controls to protect all event data.",
        
        "Can I integrate EventFlow with other tools?": "Yes! EventFlow offers integrations with popular calendar systems, CRM platforms, marketing tools, payment processors, and more.",
        
        "What kinds of events work best with EventFlow?": "EventFlow is designed to handle any type of event, from small team meetings to large conferences, weddings, festivals, and corporate gatherings.",
        
        "Is there a mobile app available?": "Yes, EventFlow offers mobile applications for both iOS and Android, allowing you to manage events on the go."
    }
    
    for question, answer in faq.items():
        with st.expander(question):
            st.write(answer)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Add AI assistant chat widget
if st.session_state.active_tab != "About":
    st.sidebar.markdown("### EventFlow AI Assistant")
    user_question = st.sidebar.text_input("Ask me anything about event planning...")
    
    if user_question:
        st.sidebar.markdown("**AI Assistant:**")
        
        # Predefined responses for common questions
        responses = {
            "venue": "I recommend choosing a venue that can accommodate about 20-30% more guests than your expected attendance. This ensures comfortable space and accounts for last-minute registrations.",
            "budget": "A good rule of thumb is to allocate 50% of your budget to must-have items (venue, food, basic equipment) and 30% to enhancement items. Keep 20% as contingency for unexpected expenses.",
            "food": "For a full-day event, plan for morning refreshments, lunch, and an afternoon snack. Budget approximately $25-45 per person depending on your location and event type.",
            "schedule": "For optimal attendee engagement, limit session lengths to 45-60 minutes with 15-30 minute breaks between sessions. Include networking opportunities throughout the day.",
        }
        
        response = ""
        for keyword, resp in responses.items():
            if keyword in user_question.lower():
                response = resp
                break
        
        if not response:
            response = "I'm happy to help with your event planning needs! Could you provide more specific details about what you're looking for?"
        
        st.sidebar.write(response)
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("**Popular questions:**")
        suggestions = [
            "How do I choose the right venue size?",
            "What's the best way to allocate my budget?",
            "How much should I budget for food?",
            "What's an ideal event schedule?"
        ]
        
        for suggestion in suggestions:
            if st.sidebar.button(suggestion, key=f"suggestion_{suggestion}"):
                st.session_state.active_suggestion = suggestion
                st.rerun()

# Add emergency contact section
if st.session_state.authenticated and st.session_state.current_user_type in ["organiser", "administrator"]:
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Emergency Contacts")
    
    if st.sidebar.button("🚨 Emergency Button", type="primary"):
        st.sidebar.error("Emergency services contacted!")
        st.sidebar.markdown("""
        **Local Police:** 555-123-4567  
        **Fire Department:** 555-123-8901  
        **Medical Services:** 555-123-5678
        """)

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.write("©️ 2025 EventFlow AI")
with col2:
    st.write("[Terms of Service](/) | [Privacy Policy](/) | [Help Center](/)")
with col3:
    st.write("Made with ❤️ by Your Team")
