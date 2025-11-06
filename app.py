import streamlit as st
from rag_database import Neo4jDB
from rag_processor import PDFProcessor
from rag_qa_chain import QAChain
import rag_config as config
import os
import time

# Page config
st.set_page_config(
    page_title="RAG PDF Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional, realistic UI
st.markdown("""
<style>
    /* Import professional fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    /* Global Styles */
    .main {
        font-family: 'Inter', sans-serif;
        background-color: #fafbfc;
    }
    
    /* Professional Header */
    .app-header {
        background: #ffffff;
        border-bottom: 1px solid #e1e5e9;
        padding: 1.5rem 0;
        margin-bottom: 2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .app-header h1 {
        font-size: 2rem;
        font-weight: 600;
        color: #1a1a1a;
        margin: 0;
        letter-spacing: -0.025em;
    }
    
    .app-header p {
        font-size: 0.95rem;
        color: #6b7280;
        margin: 0.25rem 0 0 0;
        font-weight: 400;
    }
    
    /* Professional Cards */
    .card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        transition: box-shadow 0.2s ease;
    }
    
    .card:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    }
    
    .card-header {
        font-size: 1rem;
        font-weight: 600;
        color: #374151;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Professional Buttons */
    .stButton > button {
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        font-size: 0.875rem;
        transition: all 0.2s ease;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    .stButton > button:hover {
        background: #1d4ed8;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transform: translateY(-1px);
    }
    
    /* Secondary Button Style */
    .secondary-button {
        background: #f3f4f6;
        color: #374151;
        border: 1px solid #d1d5db;
    }
    
    .secondary-button:hover {
        background: #e5e7eb;
        color: #1f2937;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: #f9fafb;
        border-right: 1px solid #e5e7eb;
    }
    
    /* Professional Chat Messages */
    .chat-message {
        padding: 1rem 1.25rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        max-width: 85%;
        word-wrap: break-word;
    }
    
    .user-message {
        background: #2563eb;
        color: white;
        margin-left: auto;
        border-bottom-right-radius: 4px;
    }
    
    .assistant-message {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        margin-right: auto;
        border-bottom-left-radius: 4px;
    }
    
    .message-header {
        font-size: 0.75rem;
        font-weight: 500;
        margin-bottom: 0.5rem;
        opacity: 0.8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .response-container {
        background: #ffffff;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        margin-top: 0.5rem;
        line-height: 1.7;
        color: #374151;
        white-space: pre-wrap;
    }
    
    /* Professional Progress Bars */
    .stProgress > div > div > div > div {
        background: #2563eb;
    }
    
    /* Professional Metrics */
    .metric-container {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 6px;
        padding: 1rem;
        text-align: center;
    }
    
    .metric-value {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1f2937;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .metric-label {
        font-size: 0.75rem;
        color: #6b7280;
        margin-top: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Professional Status Messages */
    .status-success {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: #166534;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        font-size: 0.875rem;
    }
    
    .status-error {
        background: #fef2f2;
        border: 1px solid #fecaca;
        color: #dc2626;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        font-size: 0.875rem;
    }
    
    .status-warning {
        background: #fffbeb;
        border: 1px solid #fed7aa;
        color: #d97706;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        font-size: 0.875rem;
    }
    
    /* Professional File Upload */
    .upload-container {
        border: 2px dashed #d1d5db;
        border-radius: 8px;
        padding: 2rem;
        text-align: center;
        background: #fafbfc;
        transition: all 0.2s ease;
    }
    
    .upload-container:hover {
        border-color: #2563eb;
        background: #f8fafc;
    }
    
    /* Professional Animations */
    .fade-in {
        animation: fadeIn 0.3s ease-out;
    }
    
    @keyframes fadeIn {
        from { 
            opacity: 0; 
            transform: translateY(8px); 
        }
        to { 
            opacity: 1; 
            transform: translateY(0); 
        }
    }
    
    .slide-in-left {
        animation: slideInLeft 0.3s ease-out;
    }
    
    @keyframes slideInLeft {
        from { 
            opacity: 0; 
            transform: translateX(-20px); 
        }
        to { 
            opacity: 1; 
            transform: translateX(0); 
        }
    }
    
    /* Professional Scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f5f9;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #cbd5e1;
        border-radius: 3px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #94a3b8;
    }
    
    /* Loading Spinner */
    .spinner {
        border: 2px solid #e5e7eb;
        border-top: 2px solid #2563eb;
        border-radius: 50%;
        width: 16px;
        height: 16px;
        animation: spin 0.8s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Professional Form Elements */
    .stTextInput > div > div > input {
        border: 1px solid #d1d5db;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-size: 0.875rem;
        transition: all 0.2s ease;
        background: #ffffff;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #2563eb;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
        outline: none;
    }
    
    .stTextInput > div > div > input:hover {
        border-color: #9ca3af;
    }
    
    /* Enhanced Login Page Styles */
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        padding: 2rem;
    }
    
    .login-form {
        background: #ffffff;
        border-radius: 12px;
        padding: 2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        border: 1px solid #e5e7eb;
    }
    
    .form-group {
        margin-bottom: 1.5rem;
    }
    
    .form-label {
        display: block;
        font-size: 0.875rem;
        font-weight: 500;
        color: #374151;
        margin-bottom: 0.5rem;
    }
    
    .form-input {
        width: 100%;
        padding: 0.75rem 1rem;
        border: 1px solid #d1d5db;
        border-radius: 8px;
        font-size: 0.875rem;
        transition: all 0.2s ease;
        background: #ffffff;
    }
    
    .form-input:focus {
        border-color: #2563eb;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
        outline: none;
    }
    
    .form-input:hover {
        border-color: #9ca3af;
    }
    
    .form-button {
        width: 100%;
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-size: 0.875rem;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.2s ease;
        margin-top: 0.5rem;
    }
    
    .form-button:hover {
        background: #1d4ed8;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
    }
    
    .form-button:active {
        transform: translateY(0);
    }
    
    .form-divider {
        display: flex;
        align-items: center;
        margin: 1.5rem 0;
        color: #6b7280;
        font-size: 0.875rem;
    }
    
    .form-divider::before,
    .form-divider::after {
        content: '';
        flex: 1;
        height: 1px;
        background: #e5e7eb;
    }
    
    .form-divider span {
        padding: 0 1rem;
        background: #ffffff;
    }
    
    .brand-logo {
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .brand-logo h1 {
        font-size: 1.875rem;
        font-weight: 700;
        color: #1f2937;
        margin: 0;
        letter-spacing: -0.025em;
    }
    
    .brand-logo p {
        font-size: 0.875rem;
        color: #6b7280;
        margin: 0.5rem 0 0 0;
    }
    
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 1.5rem;
        margin-top: 2rem;
    }
    
    .feature-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.2s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        border-color: #cbd5e1;
    }
    
    .feature-icon {
        width: 48px;
        height: 48px;
        background: #2563eb;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 1rem;
        font-size: 1.5rem;
        color: white;
    }
    
    .feature-title {
        font-size: 1rem;
        font-weight: 600;
        color: #374151;
        margin-bottom: 0.5rem;
    }
    
    .feature-description {
        font-size: 0.875rem;
        color: #6b7280;
        line-height: 1.5;
    }
    
    .auth-tabs {
        display: flex;
        border-bottom: 1px solid #e5e7eb;
        margin-bottom: 1.5rem;
    }
    
    .auth-tab {
        flex: 1;
        padding: 0.75rem 1rem;
        text-align: center;
        font-size: 0.875rem;
        font-weight: 500;
        color: #6b7280;
        cursor: pointer;
        border-bottom: 2px solid transparent;
        transition: all 0.2s ease;
    }
    
    .auth-tab.active {
        color: #2563eb;
        border-bottom-color: #2563eb;
    }
    
    .auth-tab:hover {
        color: #374151;
    }
    
    /* Professional Dividers */
    .section-divider {
        height: 1px;
        background: #e5e7eb;
        margin: 1.5rem 0;
    }
    
    /* Professional Code Blocks */
    .code-block {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 1rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.875rem;
        color: #374151;
    }
    
    /* Professional Empty States */
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        color: #6b7280;
    }
    
    .empty-state-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
        opacity: 0.5;
    }
    
    .empty-state-title {
        font-size: 1.125rem;
        font-weight: 600;
        color: #374151;
        margin-bottom: 0.5rem;
    }
    
    .empty-state-description {
        font-size: 0.875rem;
        color: #6b7280;
        line-height: 1.5;
    }
</style>
""", unsafe_allow_html=True)

# Create images directory if it doesn't exist
images_dir = os.path.join(os.getcwd(), "images")
os.makedirs(images_dir, exist_ok=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'username' not in st.session_state:
    st.session_state.username = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'neo4j_db' not in st.session_state:
    st.session_state.neo4j_db = Neo4jDB()
if 'pdf_processor' not in st.session_state:
    st.session_state.pdf_processor = PDFProcessor()
if 'qa_chain' not in st.session_state:
    st.session_state.qa_chain = QAChain()

def login_page():
    """Premium Enterprise Login and Registration Page"""
    # Initialize tab state
    if 'login_tab' not in st.session_state:
        st.session_state.login_tab = 'signin'
    
    # Hero section with professional branding
    st.markdown("""
    <div style="background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); padding: 3rem 0; margin-bottom: 3rem;">
        <div class="brand-logo">
            <h1>Document Intelligence</h1>
            <p>Enterprise-grade AI-powered document analysis platform</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Main content container
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        # Authentication container
        st.markdown("""
        <div class="login-container">
           
        """, unsafe_allow_html=True)
        
        # Tab buttons
        col_tab1, col_tab2 = st.columns(2)
        with col_tab1:
            if st.button("Sign In", key="signin_tab", use_container_width=True):
                st.session_state.login_tab = 'signin'
                st.rerun()
        with col_tab2:
            if st.button("Create Account", key="signup_tab", use_container_width=True):
                st.session_state.login_tab = 'signup'
                st.rerun()
        
        # Show appropriate form based on selected tab
        if st.session_state.login_tab == 'signin':
            # Sign In Form
            st.markdown("""
            <div class="form-group">
                <label class="form-label">Username</label>
            </div>
            """, unsafe_allow_html=True)
            
            username = st.text_input(
                "", 
                key="login_username",
                placeholder="Enter your username",
                label_visibility="collapsed"
            )
            
            st.markdown("""
            <div class="form-group">
                <label class="form-label">Password</label>
            </div>
            """, unsafe_allow_html=True)
            
            password = st.text_input(
                "", 
                type="password", 
                key="login_password",
                placeholder="Enter your password",
                label_visibility="collapsed"
            )
            
            if st.button("Sign In", key="login_button", use_container_width=True):
                if username and password:
                    with st.spinner("Authenticating..."):
                        if st.session_state.neo4j_db.verify_user(username, password):
                            st.session_state.authenticated = True
                            st.session_state.username = username
                            st.session_state.chat_history = st.session_state.neo4j_db.get_chat_history(username)
                            st.success("Welcome back!")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error("Invalid credentials")
                else:
                    st.warning("Please enter both username and password")
        
        else:
            # Create Account Form
            st.markdown("""
            <div class="form-group">
                <label class="form-label">Username</label>
            </div>
            """, unsafe_allow_html=True)
            
            new_username = st.text_input(
                "", 
                key="register_username",
                placeholder="Choose a username",
                label_visibility="collapsed"
            )
            
            st.markdown("""
            <div class="form-group">
                <label class="form-label">Password</label>
            </div>
            """, unsafe_allow_html=True)
            
            new_password = st.text_input(
                "", 
                type="password", 
                key="register_password",
                placeholder="Create a password",
                label_visibility="collapsed"
            )
            
            st.markdown("""
            <div class="form-group">
                <label class="form-label">Confirm Password</label>
            </div>
            """, unsafe_allow_html=True)
            
            confirm_password = st.text_input(
                "", 
                type="password", 
                key="confirm_password",
                placeholder="Confirm your password",
                label_visibility="collapsed"
            )
            
            if st.button("Create Account", key="register_button", use_container_width=True):
                if new_username and new_password and confirm_password:
                    if new_password == confirm_password:
                        with st.spinner("Creating account..."):
                            if st.session_state.neo4j_db.register_user(new_username, new_password):
                                st.success("Account created successfully. Please sign in.")
                                st.session_state.login_tab = 'signin'
                                st.rerun()
                            else:
                                st.error("Username already exists")
                    else:
                        st.error("Passwords do not match")
                else:
                    st.warning("Please fill all fields")
        
        st.markdown("</div></div>", unsafe_allow_html=True)
    
    # Features section with enhanced design
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; margin: 3rem 0;">
        <h2 style="font-size: 1.5rem; font-weight: 600; color: #374151; margin-bottom: 0.5rem;">Platform Capabilities</h2>
        <p style="color: #6b7280; font-size: 0.875rem;">Everything you need for intelligent document analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-card">
            <div class="feature-icon">📄</div>
            <div class="feature-title">Advanced Processing</div>
            <div class="feature-description">Upload and process PDF documents with state-of-the-art text extraction and analysis capabilities</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">💬</div>
            <div class="feature-title">AI-Powered Chat</div>
            <div class="feature-description">Interact with your documents using natural language queries powered by advanced AI models</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🔍</div>
            <div class="feature-title">Semantic Search</div>
            <div class="feature-description">Find relevant information quickly using intelligent semantic search across your document library</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Analytics Dashboard</div>
            <div class="feature-description">Track document insights, usage patterns, and performance metrics with comprehensive analytics</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">🔒</div>
            <div class="feature-title">Enterprise Security</div>
            <div class="feature-description">Bank-grade security with encrypted storage, secure authentication, and compliance standards</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">⚡</div>
            <div class="feature-title">High Performance</div>
            <div class="feature-description">Lightning-fast processing with optimized vector databases and scalable infrastructure</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("""
    <div style="text-align: center; margin-top: 4rem; padding: 2rem 0; border-top: 1px solid #e5e7eb;">
        <p style="color: #6b7280; font-size: 0.875rem; margin: 0;">
            © 2025 Tetrascience. All rights reserved.
        </p>
    </div>
    """, unsafe_allow_html=True)

def show_analytics_dashboard():
    """Display comprehensive analytics dashboard"""
    st.markdown("""
    <div class="app-header fade-in">
        <h1>Analytics Dashboard</h1>
        <p>Track document insights, usage patterns, and performance metrics</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Back button
    if st.button("← Back to Chat", key="back_to_chat"):
        st.session_state.show_analytics = False
        st.rerun()
    
    try:
        # Get user analytics
        analytics = st.session_state.neo4j_db.get_user_analytics(st.session_state.username)
        
        # Ensure analytics data structure is properly initialized
        if not analytics:
            st.warning("No analytics data available yet.")
            st.info("Upload some documents and ask questions to see analytics.")
            return
            
        # Ensure all required keys exist
        analytics.setdefault('documents', {})
        analytics.setdefault('queries', {})
        analytics.setdefault('recent_activity', [])
        analytics.setdefault('document_list', [])
        
        # Overview metrics
        st.markdown("""
        <div class="card fade-in">
            <div class="card-header">
                Overview Metrics
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📄 Documents",
                analytics['documents']['total'],
                help="Total documents uploaded"
            )
        
        with col2:
            st.metric(
                "💬 Queries",
                analytics['queries']['total'],
                help="Total questions asked"
            )
        
        with col3:
            total_size_mb = analytics['documents']['total_size'] / (1024 * 1024) if analytics['documents']['total_size'] else 0
            st.metric(
                "💾 Storage Used",
                f"{total_size_mb:.1f} MB",
                help="Total storage used"
            )
        
        with col4:
            avg_response = analytics['queries']['avg_response_time']
            st.metric(
                "⚡ Avg Response",
                f"{avg_response:.2f}s" if avg_response else "0.00s",
                help="Average response time"
            )
        
        # Document type breakdown
        if analytics['documents']['pdf_count'] > 0 or analytics['documents']['url_count'] > 0:
            st.markdown("""
            <div class="card fade-in">
                <div class="card-header">
                    Document Types
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric(
                    "📄 PDF Documents",
                    analytics['documents']['pdf_count'],
                    help="Documents uploaded directly as PDF files"
                )
            
            with col2:
                st.metric(
                    "🌐 URL Documents",
                    analytics['documents']['url_count'],
                    help="Documents processed from URLs"
                )
        
        # Performance metrics
        st.markdown("""
        <div class="card fade-in">
            <div class="card-header">
                Performance Metrics
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div style="padding: 1rem; background: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0;">
                <h4 style="color: #374151; margin-bottom: 1rem;">📊 Document Processing</h4>
                <div style="margin-bottom: 0.5rem;">
                    <strong>Average Processing Time:</strong> 
                    <span style="color: #2563eb;">{:.2f}s</span>
                </div>
                <div style="margin-bottom: 0.5rem;">
                    <strong>Last Upload:</strong> 
                    <span style="color: #6b7280;">{}</span>
                </div>
            </div>
            """.format(
                analytics['documents']['avg_processing_time'] or 0,
                analytics['documents']['last_upload'] or "Never"
            ), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div style="padding: 1rem; background: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0;">
                <h4 style="color: #374151; margin-bottom: 1rem;">🔍 Query Performance</h4>
                <div style="margin-bottom: 0.5rem;">
                    <strong>Average Sources:</strong> 
                    <span style="color: #2563eb;">{:.1f}</span>
                </div>
                <div style="margin-bottom: 0.5rem;">
                    <strong>Last Query:</strong> 
                    <span style="color: #6b7280;">{}</span>
                </div>
            </div>
            """.format(
                analytics['queries']['avg_sources'] or 0,
                analytics['queries']['last_query'] or "Never"
            ), unsafe_allow_html=True)
        
        # Recent activity
        if analytics['recent_activity']:
            st.markdown("""
            <div class="card fade-in">
                <div class="card-header">
                    Recent Activity
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            for activity in analytics['recent_activity'][:5]:
                # Handle missing or None values gracefully
                query_text = activity.get('query_text', 'No query text') or 'No query text'
                response_time = activity.get('response_time', 0) or 0
                
                st.markdown(f"""
                <div style="padding: 0.75rem; background: #f8fafc; border-radius: 6px; margin-bottom: 0.5rem; border-left: 3px solid #2563eb;">
                    <div style="font-weight: 600; color: #374151;">{query_text[:100]}...</div>
                    <div style="color: #6b7280; font-size: 0.875rem; margin-top: 0.25rem;">
                        Response time: {response_time:.2f}s
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # Document list
        if analytics['document_list']:
            st.markdown("""
            <div class="card fade-in">
                <div class="card-header">
                    Document Library
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            for doc in analytics['document_list'][:10]:
                # Handle missing or None values gracefully
                file_size = doc.get('file_size', 0) or 0
                processing_time = doc.get('processing_time', 0) or 0
                filename = doc.get('filename', 'Unknown') or 'Unknown'
                source_type = doc.get('source_type', 'pdf') or 'pdf'
                
                file_size_mb = file_size / (1024 * 1024) if file_size else 0
                
                # Different styling based on source type
                border_color = "#10b981" if source_type == 'url' else "#2563eb"
                source_icon = "🌐" if source_type == 'url' else "📄"
                source_label = "URL Document" if source_type == 'url' else "PDF Document"
                
                st.markdown(f"""
                <div style="padding: 0.75rem; background: #f8fafc; border-radius: 6px; margin-bottom: 0.5rem; border-left: 3px solid {border_color};">
                    <div style="font-weight: 600; color: #374151;">
                        {source_icon} {filename}
                        <span style="font-size: 0.75rem; color: #6b7280; font-weight: normal; margin-left: 0.5rem;">({source_label})</span>
                    </div>
                    <div style="color: #6b7280; font-size: 0.875rem; margin-top: 0.25rem;">
                        Size: {file_size_mb:.1f} MB | Processing: {processing_time:.2f}s
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
    except Exception as e:
        st.error(f"Error loading analytics: {str(e)}")
        st.info("Analytics data will be available after you upload documents and ask questions.")
        
        # Debug information
        with st.expander("Debug Information", expanded=False):
            st.code(f"""
            Error: {str(e)}
            Error Type: {type(e).__name__}
            
            This error typically occurs when:
            1. No documents have been uploaded yet
            2. Database connection issues
            3. Missing analytics data fields
            
            Try uploading a document and asking a question first.
            """)

def show_chat_interface():
    """Display the main chat interface"""
    st.markdown("""
    <div class="app-header fade-in">
        <h1>Document Chat Interface</h1>
        <p>Ask questions and get intelligent answers from your documents</p>
    </div>
    """, unsafe_allow_html=True)

def main_app():
    """Professional Main Application Page"""
    # Sidebar
    with st.sidebar:
        # User profile section
        st.markdown(f"""
        <div class="card slide-in-left">
            <div class="card-header">
                Account
            </div>
            <div style="text-align: center; margin-top: 1rem;">
                <div style="width: 60px; height: 60px; background: #2563eb; border-radius: 50%; margin: 0 auto 0.75rem; display: flex; align-items: center; justify-content: center; color: white; font-weight: 600; font-size: 1.25rem;">
                    {st.session_state.username[0].upper()}
                </div>
                <div style="font-weight: 600; color: #374151;">{st.session_state.username}</div>
                <div style="font-size: 0.875rem; color: #6b7280; margin-top: 0.25rem;">Active Session</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Sign Out", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.username = None
            st.session_state.chat_history = []
            st.rerun()
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Document management section
        st.markdown("""
        <div class="card">
            <div class="card-header">
                Document Management
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # PDF Upload
        uploaded_files = st.file_uploader(
            "Upload PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Select PDF files to upload and process"
        )
        
        if uploaded_files:
            # Show uploaded files info
            st.markdown(f"""
            <div class="card">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem;">
                    <span style="font-size: 1rem; color: #2563eb;">📄</span>
                    <span style="font-weight: 600; color: #374151;">{len(uploaded_files)} file(s) selected</span>
                </div>
                <div style="max-height: 120px; overflow-y: auto; font-size: 0.875rem; color: #6b7280;">
            """, unsafe_allow_html=True)
            
            for file in uploaded_files:
                st.markdown(f"• {file.name}")
            
            st.markdown("</div></div>", unsafe_allow_html=True)
            
            if st.button("Process Documents", use_container_width=True):
                total_files = len(uploaded_files)
                
                # Create progress tracking elements
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                success_count = 0
                failed_count = 0
                
                # Processing with clean feedback
                with st.spinner("Processing documents..."):
                    for idx, uploaded_file in enumerate(uploaded_files, 1):
                        # Update progress
                        progress = idx / total_files
                        progress_bar.progress(progress)
                        status_text.text(f"Processing {idx}/{total_files}: {uploaded_file.name}")
                        
                        # Print to terminal
                        print(f"\n{'='*80}")
                        print(f"[{idx}/{total_files}] Processing: {uploaded_file.name}")
                        print(f"{'='*80}")
                        
                        try:
                            start_time = time.time()
                            
                            result = st.session_state.pdf_processor.process_pdf(
                                uploaded_file,
                                uploaded_file.name
                            )
                            
                            if result and (result.get("success") if isinstance(result, dict) else result):
                                processing_time = time.time() - start_time
                                file_size = len(uploaded_file.getvalue())
                                
                                # Get images data if available
                                images_data = result.get("images", []) if isinstance(result, dict) else []
                                
                                # Track analytics
                                st.session_state.neo4j_db.track_document_upload(
                                    st.session_state.username,
                                    uploaded_file.name,
                                    file_size,
                                    processing_time,
                                    'pdf',
                                    images_data
                                )
                                
                                success_count += 1
                                st.success(f"✓ {uploaded_file.name}")
                            else:
                                failed_count += 1
                                st.error(f"✗ {uploaded_file.name}")
                        except Exception as e:
                            failed_count += 1
                            st.error(f"✗ {uploaded_file.name}: {str(e)[:50]}...")
                            print(f"ERROR: {e}")
                
                # Final summary
                progress_bar.progress(1.0)
                status_text.text("Processing complete")
                
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                
                # Clean summary metrics
                st.markdown("""
                <div class="card">
                    <div class="card-header">
                        Processing Summary
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div class="metric-container">
                        <div class="metric-value">{total_files}</div>
                        <div class="metric-label">Total Files</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="metric-container">
                        <div class="metric-value">{success_count}</div>
                        <div class="metric-label">Successful</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <div class="metric-container">
                        <div class="metric-value">{failed_count}</div>
                        <div class="metric-label">Failed</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                if success_count > 0:
                    st.markdown(f"""
                    <div class="status-success">
                        Successfully processed {success_count}/{total_files} document(s). You can now chat with your documents.
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="status-error">
                        Failed to process any documents. Please check the file format and try again.
                    </div>
                    """, unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # URL processing section
        st.markdown("""
        <div class="card">
            <div class="card-header">
                URL Processing
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        url_file = st.file_uploader(
            "Upload URL list",
            type=['txt'],
            help="Upload a text file containing PDF URLs (one per line)"
        )
        
        if url_file:
            if st.button("Process URLs", use_container_width=True):
                # Read URLs from uploaded file
                urls = url_file.read().decode('utf-8').strip().split('\n')
                urls = [url.strip() for url in urls if url.strip() and not url.startswith('#')]
                
                if urls:
                    total_urls = len(urls)
                    st.info(f"Processing {total_urls} URLs...")
                    
                    # Append to urls.txt
                    with open(config.URLS_FILE, 'a') as f:
                        for url in urls:
                            f.write(f"\n{url}")
                    
                    # Create progress tracking elements
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    success_count = 0
                    failed_count = 0
                    
                    # Processing with clean feedback
                    with st.spinner("Processing URLs..."):
                        for idx, url in enumerate(urls, 1):
                            # Update progress
                            progress = idx / total_urls
                            progress_bar.progress(progress)
                            status_text.text(f"Processing URL {idx}/{total_urls}")
                            
                            # Print to terminal
                            print(f"\n{'='*80}")
                            print(f"[{idx}/{total_urls}] Processing URL: {url}")
                            print(f"{'='*80}")
                            
                            try:
                                start_time = time.time()
                                
                                if st.session_state.pdf_processor.process_url(url):
                                    processing_time = time.time() - start_time
                                    
                                    # Track analytics for URL processing
                                    # Extract filename from URL for tracking
                                    url_filename = url.split('/')[-1] if '/' in url else url
                                    if not url_filename or '.' not in url_filename:
                                        url_filename = f"url_document_{idx}"
                                    
                                    # Estimate file size (we don't have actual size for URLs)
                                    estimated_size = 1024 * 1024  # 1MB estimate
                                    
                                    st.session_state.neo4j_db.track_document_upload(
                                        st.session_state.username,
                                        url_filename,
                                        estimated_size,
                                        processing_time,
                                        source_type='url'
                                    )
                                    
                                    success_count += 1
                                    st.success(f"✓ {url}")
                                else:
                                    failed_count += 1
                                    st.error(f"✗ {url}")
                            except Exception as e:
                                failed_count += 1
                                st.error(f"✗ {url}: {str(e)[:50]}...")
                                print(f"ERROR: {e}")
                    
                    # Final summary
                    progress_bar.progress(1.0)
                    status_text.text("Processing complete")
                    
                    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                    
                    # Clean summary
                    st.markdown("""
                    <div class="card">
                        <div class="card-header">
                            URL Processing Summary
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(f"""
                        <div class="metric-container">
                            <div class="metric-value">{total_urls}</div>
                            <div class="metric-label">Total URLs</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col2:
                        st.markdown(f"""
                        <div class="metric-container">
                            <div class="metric-value">{success_count}</div>
                            <div class="metric-label">Successful</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col3:
                        st.markdown(f"""
                        <div class="metric-container">
                            <div class="metric-value">{failed_count}</div>
                            <div class="metric-label">Failed</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    if success_count > 0:
                        st.markdown(f"""
                        <div class="status-success">
                            Successfully processed {success_count}/{total_urls} URL(s). You can now chat with your documents.
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div class="status-error">
                            Failed to process any URLs. Please check the URLs and try again.
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.warning("No valid URLs found in file")
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Chat management section
        st.markdown("""
        <div class="card">
            <div class="card-header">
                Chat Management
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.neo4j_db.clear_chat_history(st.session_state.username)
            st.session_state.chat_history = []
            st.success("Chat history cleared")
            time.sleep(1)
            st.rerun()
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Analytics Dashboard section
        st.markdown("""
        <div class="card">
            <div class="card-header">
                Analytics Dashboard
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("📊 View Analytics", use_container_width=True):
            st.session_state.show_analytics = True
            st.rerun()
    
    # Check if analytics should be shown
    if 'show_analytics' not in st.session_state:
        st.session_state.show_analytics = False
    
    if st.session_state.show_analytics:
        show_analytics_dashboard()
    else:
        show_chat_interface()
        
        # Chat container with professional styling
        chat_container = st.container()
        with chat_container:
            if not st.session_state.chat_history:
                # Professional empty state
                st.markdown("""
                <div class="empty-state fade-in">
                    <div class="empty-state-icon">💬</div>
                    <div class="empty-state-title">Start a Conversation</div>
                    <div class="empty-state-description">
                        Upload some documents and start asking questions. The AI will help you find the information you need from your PDF files.
                    </div>
                    <div style="margin-top: 2rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
                        <div style="padding: 1rem; background: #f8fafc; border-radius: 6px; border: 1px solid #e2e8f0;">
                            <div style="font-size: 1.5rem; margin-bottom: 0.5rem; color: #2563eb;">📄</div>
                            <div style="font-weight: 600; color: #374151; margin-bottom: 0.25rem;">Upload Documents</div>
                            <div style="font-size: 0.875rem; color: #6b7280;">Use the sidebar to upload PDF files</div>
                        </div>
                        <div style="padding: 1rem; background: #f8fafc; border-radius: 6px; border: 1px solid #e2e8f0;">
                            <div style="font-size: 1.5rem; margin-bottom: 0.5rem; color: #2563eb;">💬</div>
                            <div style="font-weight: 600; color: #374151; margin-bottom: 0.25rem;">Ask Questions</div>
                            <div style="font-size: 0.875rem; color: #6b7280;">Type your questions in the input below</div>
                        </div>
                        <div style="padding: 1rem; background: #f8fafc; border-radius: 6px; border: 1px solid #e2e8f0;">
                            <div style="font-size: 1.5rem; margin-bottom: 0.5rem; color: #2563eb;">🔍</div>
                            <div style="font-weight: 600; color: #374151; margin-bottom: 0.25rem;">Get Answers</div>
                            <div style="font-size: 0.875rem; color: #6b7280;">Receive intelligent responses with sources</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Display chat history with professional styling
                for message in st.session_state.chat_history:
                    if message["role"] == "user":
                        st.markdown(f"""
                        <div class="chat-message user-message fade-in">
                            <div class="message-header">You</div>
                            <div>{message["content"]}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div class="chat-message assistant-message fade-in">
                            <div class="message-header">Assistant</div>
                        """, unsafe_allow_html=True)
                        st.markdown(message["content"])
                        st.markdown("</div>", unsafe_allow_html=True)
                        
                        if "sources" in message and message["sources"]:
                            with st.expander(f"📚 Sources ({len(message['sources'])})", expanded=False):
                                for i, source in enumerate(message["sources"], 1):
                                    st.markdown(f"""
                                    <div style="padding: 0.75rem; background: #f8fafc; border-radius: 6px; margin-bottom: 0.5rem; border-left: 3px solid #2563eb;">
                                        <div style="font-weight: 600; color: #374151; font-size: 0.95rem;">{i}. {source['source']}</div>
                                        <div style="color: #6b7280; font-size: 0.875rem; margin-top: 0.25rem;">Page {source['page']}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                        
                        # Display images if available in history
                        if "images" in message and message["images"] and len(message["images"]) > 0:
                            with st.expander(f"🖼️ Related Images ({len(message['images'])})", expanded=False):
                                cols = st.columns(3)
                                for idx, img_data in enumerate(message["images"]):
                                    col_idx = idx % 3
                                    with cols[col_idx]:
                                        try:
                                            if os.path.exists(img_data["path"]):
                                                st.image(img_data["path"], caption=f"Page {img_data['page']}", use_container_width=True)
                                        except:
                                            pass
                        elif "images" in message and (not message["images"] or len(message["images"]) == 0):
                            with st.expander("🖼️ Related Images", expanded=False):
                                st.info("ℹ️ No relevant images found for this query.")
    
    # Professional chat input
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    prompt = st.chat_input(
        "Ask a question about your documents...",
        key="chat_input"
    )
    
    if prompt:
        # Add user message to chat
        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })
        
        # Save to Neo4j
        st.session_state.neo4j_db.save_chat_message(
            st.session_state.username,
            "user",
            prompt
        )
        
        # Display user message immediately
        st.markdown(f"""
        <div class="chat-message user-message fade-in">
            <div class="message-header">You</div>
            <div>{prompt}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Get response with streaming
        start_time = time.time()
        
        # Create placeholders for streaming
        message_placeholder = st.empty()
        sources_placeholder = st.empty()
        images_placeholder = st.empty()
        loading_placeholder = st.empty()
        
        # Define loading stages
        loading_stages = [
            "Analysing user query...",
            "Searching in database...",
            "Generating response..."
        ]
        stage_interval = 0.8  # Equal interval for each stage
        
        # ⚡ PARALLELIZATION: Start search in background while showing loading stages
        import threading
        import queue
        
        # Queue to communicate between threads
        generator_queue = queue.Queue()
        search_complete = threading.Event()
        
        # Capture session state objects before threading (session state not thread-safe)
        qa_chain = st.session_state.qa_chain
        chat_history = st.session_state.chat_history.copy() if st.session_state.chat_history else []
        
        def start_search():
            """Background thread: Start the search and generator creation"""
            try:
                gen = qa_chain.get_answer_stream(
                    prompt,
                    chat_history,
                    filter_images=True
                )
                generator_queue.put(("success", gen))
            except Exception as e:
                generator_queue.put(("error", e))
            finally:
                search_complete.set()
        
        # Start search in background thread immediately
        search_thread = threading.Thread(target=start_search, daemon=True)
        search_thread.start()
        
        # Show loading stages while search happens in parallel
        # Force display all 3 stages at minimum, then keep cycling
        stage_idx = 0
        min_stages_shown = 0
        
        while not search_complete.is_set() or min_stages_shown < 3:
            # Display current loading stage (cycle through all 3)
            stage_text = loading_stages[stage_idx % len(loading_stages)]
            with loading_placeholder.container():
                st.markdown(f"""
                <div style="padding: 1rem; background: #f8fafc; border-radius: 8px; margin: 1rem 0; border-left: 3px solid #2563eb;">
                    <div style="display: flex; align-items: center; gap: 0.75rem;">
                        <div class="spinner"></div>
                        <span style="color: #374151; font-weight: 500;">{stage_text}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Wait for the stage interval
            time.sleep(stage_interval)
            
            # Move to next stage (cycles: 0 -> 1 -> 2 -> 0 -> 1 -> 2 ...)
            stage_idx += 1
            min_stages_shown += 1
            
            # After showing minimum 3 stages, break if search is complete
            if min_stages_shown >= 3 and search_complete.is_set():
                break
        
        # Get the generator from the queue
        try:
            result_type, result = generator_queue.get(timeout=0.5)
            if result_type == "error":
                raise result
            answer_generator = result
        except queue.Empty:
            # If generator not ready yet, wait for thread to complete
            search_thread.join(timeout=2.0)
            result_type, result = generator_queue.get()
            if result_type == "error":
                raise result
            answer_generator = result
        
        # Stream response
        full_response = ""
        sources = []
        images = []
        first_chunk_received = False
        
        # Process chunks - spinner will continue showing "Generating response..." until first chunk
        for chunk in answer_generator:
            if chunk.get("answer_chunk"):
                # Clear spinner once we start receiving content
                if not first_chunk_received:
                    loading_placeholder.empty()
                    first_chunk_received = True
                
                full_response = chunk["answer"]
                
                # Update the message with streaming text in a box
                with message_placeholder.container():
                    st.markdown("""
                    <div class="chat-message assistant-message fade-in">
                        <div class="message-header">Assistant</div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"{full_response}▌")
                    st.markdown("</div>", unsafe_allow_html=True)
            
            if chunk.get("done"):
                # Clear loading indicator
                loading_placeholder.empty()
                
                # Final update without cursor in a box
                with message_placeholder.container():
                    st.markdown("""
                    <div class="chat-message assistant-message fade-in">
                        <div class="message-header">Assistant</div>
                    """, unsafe_allow_html=True)
                    st.markdown(chunk['answer'])
                    st.markdown("</div>", unsafe_allow_html=True)
                
                sources = chunk.get("sources", [])
                images = chunk.get("images", [])
                full_response = chunk["answer"]
        
        response_time = time.time() - start_time
        sources_count = len(sources)
        
        # Track query analytics
        st.session_state.neo4j_db.track_query_analytics(
            st.session_state.username,
            prompt,
            response_time,
            sources_count
        )
        
        # Display sources if available in expander
        if sources:
            with sources_placeholder.container():
                with st.expander(f"📚 Sources ({len(sources)})", expanded=True):
                    for i, source in enumerate(sources, 1):
                        st.markdown(f"""
                        <div style="padding: 0.75rem; background: #f8fafc; border-radius: 6px; margin-bottom: 0.5rem; border-left: 3px solid #2563eb;">
                            <div style="font-weight: 600; color: #374151; font-size: 0.95rem;">{i}. {source['source']}</div>
                            <div style="color: #6b7280; font-size: 0.875rem; margin-top: 0.25rem;">Page {source['page']}</div>
                        </div>
                        """, unsafe_allow_html=True)
        
        # Display images if available (only filtered/relevant ones) in expander
        if images and len(images) > 0:
            with images_placeholder.container():
                with st.expander(f"🖼️ Related Images ({len(images)})", expanded=False):
                    # Display images in a grid (3 columns)
                    cols = st.columns(3)
                    
                    for idx, img_data in enumerate(images):
                        col_idx = idx % 3
                        with cols[col_idx]:
                            try:
                                if os.path.exists(img_data["path"]):
                                    st.image(
                                        img_data["path"],
                                        caption=f"Page {img_data['page']}",
                                        use_container_width=True
                                    )
                                else:
                                    st.caption(f"Image not found: {img_data['filename']}")
                            except Exception as img_error:
                                st.caption(f"Error loading image: {img_error}")
        else:
            # Show message if no relevant images found in expander
            with images_placeholder.container():
                with st.expander("🖼️ Related Images", expanded=False):
                    st.info("ℹ️ No relevant images found for this query.")
        
        # Add assistant message to chat
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": full_response,
            "sources": sources,
            "images": images
        })
        
        # Save to Neo4j
        st.session_state.neo4j_db.save_chat_message(
            st.session_state.username,
            "assistant",
            full_response
        )

# Main application logic
if st.session_state.authenticated:
    main_app()
else:
    login_page()
