import streamlit as st
import anthropic
import PyPDF2
import io
import json
from typing import Dict, List
import pandas as pd

st.set_page_config(page_title="PDF Document Comparator", layout="wide", page_icon="📄")

# Initialize session state
if 'documents' not in st.session_state:
    st.session_state.documents = {}
if 'comparisons' not in st.session_state:
    st.session_state.comparisons = []

def extract_text_from_pdf(pdf_file) -> str:
    """Extract text from uploaded PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page_num, page in enumerate(pdf_reader.pages):
            text += f"\n--- Page {page_num + 1} ---\n"
            text += page.extract_text()
        return text
    except Exception as e:
        return f"Error extracting text: {str(e)}"

def truncate_text(text: str, max_chars: int = 100000) -> str:
    """Truncate text to fit within API limits"""
    if len(text) > max_chars:
        return text[:max_chars] + "\n\n[... text truncated due to length ...]"
    return text

# Sidebar - API Key
st.sidebar.title("⚙️ Configuration")
api_key = st.sidebar.text_input("Anthropic API Key", type="password", help="Enter your Anthropic API key")

# Main title
st.title("📄 Integrated Resource Planning Document Comparator")
st.markdown("Upload multiple PDF documents, assign identifiers, and compare them intelligently.")

# Tabs
tab1, tab2, tab3 = st.tabs(["📤 Upload Documents", "🔍 Compare Documents", "📊 View Documents"])

# TAB 1: Upload Documents
with tab1:
    st.header("Upload PDF Documents")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload one or more PDF documents"
        )
    
    if uploaded_files:
        st.subheader("Assign Identifiers to Documents")
        
        for uploaded_file in uploaded_files:
            # Check if this file is already in session state
            file_key = uploaded_file.name
            
            col_a, col_b, col_c = st.columns([2, 2, 1])
            
            with col_a:
                st.text(f"📄 {uploaded_file.name}")
            
            with col_b:
                # Default identifier or use existing one
                default_id = st.session_state.documents.get(file_key, {}).get('identifier', uploaded_file.name.replace('.pdf', ''))
                identifier = st.text_input(
                    "Identifier",
                    value=default_id,
                    key=f"id_{file_key}",
                    label_visibility="collapsed",
                    placeholder="e.g., IRP_2024, Company_Plan_v2"
                )
            
            with col_c:
                if st.button("💾 Save", key=f"save_{file_key}"):
                    with st.spinner(f"Processing {uploaded_file.name}..."):
                        # Extract text from PDF
                        uploaded_file.seek(0)  # Reset file pointer
                        text_content = extract_text_from_pdf(uploaded_file)
                        
                        # Store in session state
                        st.session_state.documents[identifier] = {
                            'filename': uploaded_file.name,
                            'identifier': identifier,
                            'text': text_content,
                            'pages': len(PyPDF2.PdfReader(io.BytesIO(uploaded_file.getvalue())).pages),
                            'size_kb': len(uploaded_file.getvalue()) / 1024
                        }
                        st.success(f"✅ Saved as '{identifier}'")
                        st.rerun()
    
    # Display saved documents
    if st.session_state.documents:
        st.subheader("📚 Saved Documents")
        
        doc_data = []
        for identifier, doc_info in st.session_state.documents.items():
            doc_data.append({
                'Identifier': identifier,
                'Filename': doc_info['filename'],
                'Pages': doc_info['pages'],
                'Size (KB)': f"{doc_info['size_kb']:.1f}"
            })
        
        df = pd.DataFrame(doc_data)
        st.dataframe(df, use_container_width=True)
        
        # Delete documents
        st.subheader("🗑️ Remove Documents")
        cols = st.columns(4)
        for idx, identifier in enumerate(list(st.session_state.documents.keys())):
            with cols[idx % 4]:
                if st.button(f"Delete '{identifier}'", key=f"del_{identifier}"):
                    del st.session_state.documents[identifier]
                    st.rerun()

# TAB 2: Compare Documents
with tab2:
    st.header("Compare Documents")
    
    if len(st.session_state.documents) < 2:
        st.warning("⚠️ Please upload and save at least 2 documents to compare.")
    else:
        # Document selection
        st.subheader("Select Documents to Compare")
        
        available_docs = list(st.session_state.documents.keys())
        
        selected_docs = st.multiselect(
            "Choose documents",
            options=available_docs,
            default=available_docs[:2] if len(available_docs) >= 2 else available_docs,
            help="Select 2 or more documents to compare"
        )
        
        # Comparison type
        st.subheader("Comparison Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            comparison_type = st.selectbox(
                "Comparison Focus",
                [
                    "General Comparison",
                    "Key Differences",
                    "Financial Metrics",
                    "Timeline & Milestones",
                    "Resource Allocation",
                    "Risk Assessment",
                    "Technology & Infrastructure",
                    "Regulatory Compliance",
                    "Custom Query"
                ]
            )
        
        with col2:
            output_format = st.selectbox(
                "Output Format",
                ["Detailed Report", "Summary Table", "Side-by-Side", "Bullet Points"]
            )
        
        # Custom query if selected
        custom_query = ""
        if comparison_type == "Custom Query":
            custom_query = st.text_area(
                "Enter your specific comparison question",
                placeholder="e.g., Compare the renewable energy targets across all documents",
                height=100
            )
        
        # Additional options
        include_citations = st.checkbox("Include page references", value=True)
        
        # Compare button
        if st.button("🔍 Compare Documents", type="primary", disabled=len(selected_docs) < 2):
            if not api_key:
                st.error("❌ Please enter your Anthropic API key in the sidebar")
            else:
                with st.spinner("Analyzing documents..."):
                    try:
                        client = anthropic.Anthropic(api_key=api_key)
                        
                        # Build document context
                        doc_context = ""
                        for doc_id in selected_docs:
                            doc = st.session_state.documents[doc_id]
                            doc_context += f"\n\n{'='*50}\n"
                            doc_context += f"DOCUMENT: {doc_id}\n"
                            doc_context += f"Filename: {doc['filename']}\n"
                            doc_context += f"{'='*50}\n\n"
                            doc_context += truncate_text(doc['text'])
                        
                        # Build comparison prompt based on type
                        comparison_prompts = {
                            "General Comparison": "Provide a comprehensive comparison of these integrated resource planning documents. Highlight similarities and differences in approach, scope, and key findings.",
                            "Key Differences": "Identify and explain the most significant differences between these documents. Focus on strategic differences, methodology variations, and divergent conclusions.",
                            "Financial Metrics": "Compare financial projections, cost estimates, budget allocations, and economic assumptions across these documents.",
                            "Timeline & Milestones": "Compare project timelines, key milestones, implementation phases, and deadlines mentioned in these documents.",
                            "Resource Allocation": "Analyze how resources (human, financial, technological) are allocated differently across these planning documents.",
                            "Risk Assessment": "Compare risk assessments, mitigation strategies, and contingency plans outlined in these documents.",
                            "Technology & Infrastructure": "Compare technology choices, infrastructure plans, and technical specifications mentioned in these documents.",
                            "Regulatory Compliance": "Compare regulatory requirements, compliance strategies, and legal considerations across these documents.",
                            "Custom Query": custom_query
                        }
                        
                        format_instructions = {
                            "Detailed Report": "Provide a detailed, well-structured report with clear sections and subsections.",
                            "Summary Table": "Present the comparison in a structured table format with categories and findings for each document.",
                            "Side-by-Side": "Present findings side-by-side for easy comparison, organized by topic.",
                            "Bullet Points": "Use concise bullet points to highlight key comparisons and differences."
                        }
                        
                        citation_instruction = "\n\nIMPORTANT: Include specific page references for all claims (e.g., 'Document A, Page 5')." if include_citations else ""
                        
                        prompt = f"""You are an expert analyst comparing integrated resource planning documents. 

TASK: {comparison_prompts[comparison_type]}

FORMAT: {format_instructions[output_format]}
{citation_instruction}

DOCUMENTS TO COMPARE:
{doc_context}

Provide a thorough, objective analysis. Be specific and cite evidence from the documents."""

                        # Make API call
                        message = client.messages.create(
                            model="claude-sonnet-4-20250514",
                            max_tokens=4000,
                            messages=[
                                {"role": "user", "content": prompt}
                            ]
                        )
                        
                        comparison_result = message.content[0].text
                        
                        # Display results
                        st.success("✅ Comparison Complete!")
                        
                        # Store in history
                        st.session_state.comparisons.append({
                            'documents': selected_docs,
                            'type': comparison_type,
                            'result': comparison_result
                        })
                        
                        st.markdown("### 📊 Comparison Results")
                        st.markdown(comparison_result)
                        
                        # Download option
                        st.download_button(
                            label="📥 Download Comparison Report",
                            data=comparison_result,
                            file_name=f"comparison_{'-'.join(selected_docs)}.txt",
                            mime="text/plain"
                        )
                        
                    except Exception as e:
                        st.error(f"❌ Error during comparison: {str(e)}")
        
        # Comparison history
        if st.session_state.comparisons:
            st.subheader("📜 Comparison History")
            
            for idx, comp in enumerate(reversed(st.session_state.comparisons)):
                with st.expander(f"Comparison {len(st.session_state.comparisons) - idx}: {', '.join(comp['documents'])} - {comp['type']}"):
                    st.markdown(comp['result'])
                    
                    st.download_button(
                        label="📥 Download",
                        data=comp['result'],
                        file_name=f"comparison_{idx}.txt",
                        mime="text/plain",
                        key=f"download_hist_{idx}"
                    )

# TAB 3: View Documents
with tab3:
    st.header("Document Viewer")
    
    if not st.session_state.documents:
        st.info("No documents uploaded yet. Go to the 'Upload Documents' tab to add documents.")
    else:
        selected_doc = st.selectbox(
            "Select a document to view",
            options=list(st.session_state.documents.keys())
        )
        
        if selected_doc:
            doc = st.session_state.documents[selected_doc]
            
            # Document info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Filename", doc['filename'])
            with col2:
                st.metric("Pages", doc['pages'])
            with col3:
                st.metric("Size", f"{doc['size_kb']:.1f} KB")
            
            st.divider()
            
            # Search in document
            search_term = st.text_input("🔍 Search in document", placeholder="Enter keywords to search...")
            
            # Display text
            st.subheader("Document Content")
            
            if search_term:
                # Highlight search term
                highlighted_text = doc['text'].replace(
                    search_term,
                    f"**{search_term}**"
                )
                st.markdown(highlighted_text)
            else:
                st.text_area(
                    "Content",
                    value=doc['text'],
                    height=600,
                    label_visibility="collapsed"
                )
            
            # Download extracted text
            st.download_button(
                label="📥 Download Extracted Text",
                data=doc['text'],
                file_name=f"{selected_doc}_extracted.txt",
                mime="text/plain"
            )

# Instructions
with st.expander("ℹ️ How to Use This App"):
    st.markdown("""
    ## Step-by-Step Guide
    
    ### 1. Setup
    - Get your Anthropic API key from https://console.anthropic.com
    - Enter it in the sidebar
    
    ### 2. Upload Documents
    - Go to the **Upload Documents** tab
    - Click "Browse files" and select multiple PDF files
    - Assign a unique identifier to each document (e.g., "IRP_2024", "Company_A_Plan")
    - Click **Save** for each document
    
    ### 3. Compare Documents
    - Go to the **Compare Documents** tab
    - Select 2 or more documents from the dropdown
    - Choose a comparison focus (General, Financial, Timeline, etc.)
    - Select your preferred output format
    - Click **Compare Documents**
    
    ### 4. View Results
    - Review the AI-generated comparison
    - Download the report as a text file
    - Access previous comparisons in the history section
    
    ### 5. View Individual Documents
    - Go to the **View Documents** tab
    - Select a document to view its extracted text
    - Use the search feature to find specific information
    
    ## Supported Comparison Types
    - **General Comparison**: Overall similarities and differences
    - **Key Differences**: Most significant variations
    - **Financial Metrics**: Cost and budget comparisons
    - **Timeline & Milestones**: Project schedules and deadlines
    - **Resource Allocation**: Human and financial resources
    - **Risk Assessment**: Risk analysis and mitigation
    - **Technology & Infrastructure**: Technical specifications
    - **Regulatory Compliance**: Legal and compliance requirements
    - **Custom Query**: Ask your own specific question
    
    ## Tips
    - Use clear, descriptive identifiers for easy reference
    - Compare similar document types for best results
    - Use page references to verify findings in original documents
    - Download reports for offline review and sharing
    """)
