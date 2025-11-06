from langchain_openai import ChatOpenAI
from rag_processor import PDFProcessor
import rag_config as config
import re

class QAChain:
    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=0.7,
            openai_api_key=config.OPENAI_API_KEY,
            streaming=True  # Enable streaming
        )
    
    def get_answer(self, question, chat_history=None):
        """Get answer for a question using RAG with images"""
        # Search for relevant documents
        relevant_docs = self.pdf_processor.search_similar(question, top_k=5)
        
        if not relevant_docs:
            return {
                "answer": "I couldn't find any relevant information in the uploaded documents. Please upload PDFs or ensure documents are processed.",
                "sources": [],
                "images": []
            }
        
        # Create context from relevant documents
        context = "\n\n".join([
            f"[Source: {doc['source']}, Page: {doc['page']}]\n{doc['text']}"
            for doc in relevant_docs
        ])
        
        # Create prompt
        prompt_template = """You are a helpful AI assistant. Use the following pieces of context to answer the question at the end. 
If you don't know the answer based on the context, just say that you don't know, don't try to make up an answer.
Provide a detailed and comprehensive answer based on the context provided.

Context:
{context}

Chat History:
{chat_history}

Question: {question}

Detailed Answer:"""
        
        # Format chat history
        chat_history_text = ""
        if chat_history:
            for msg in chat_history[-5:]:  # Last 5 messages for context
                role = msg.get("role", "user")
                content = msg.get("content", "")
                chat_history_text += f"{role.capitalize()}: {content}\n"
        
        # Create the full prompt
        full_prompt = prompt_template.format(
            context=context,
            chat_history=chat_history_text,
            question=question
        )
        
        # Get response from LLM
        response = self.llm.invoke(full_prompt)
        answer = response.content
        
        # Extract unique sources
        sources = []
        seen_sources = set()
        for doc in relevant_docs:
            source_key = f"{doc['source']}_{doc['page']}"
            if source_key not in seen_sources:
                sources.append({
                    "source": doc['source'],
                    "page": doc['page']
                })
                seen_sources.add(source_key)
        
        # Get images for the relevant pages
        images = self.pdf_processor.get_images_for_sources(sources)
        
        return {
            "answer": answer,
            "sources": sources,
            "images": images
        }
    
    def get_answer_stream(self, question, chat_history=None, filter_images=True):
        """Get answer for a question using RAG with streaming"""
        import time
        
        # Search for relevant documents (THIS IS THE BOTTLENECK - embeddings API call)
        t1 = time.time()
        relevant_docs = self.pdf_processor.search_similar(question, top_k=5)
        search_time = time.time() - t1
        print(f"⏱️ Search time: {search_time:.2f}s", flush=True)
        
        if not relevant_docs:
            yield {
                "answer": "I couldn't find any relevant information in the uploaded documents. Please upload PDFs or ensure documents are processed.",
                "sources": [],
                "images": [],
                "done": True
            }
            return
        
        # Create context from relevant documents
        context = "\n\n".join([
            f"[Source: {doc['source']}, Page: {doc['page']}]\n{doc['text']}"
            for doc in relevant_docs
        ])
        
        # Create prompt
        prompt_template = """You are a helpful AI assistant. Use the following pieces of context to answer the question at the end. 
If you don't know the answer based on the context, just say that you don't know, don't try to make up an answer.
Provide a detailed and comprehensive answer based on the context provided.

Context:
{context}

Chat History:
{chat_history}

Question: {question}

Detailed Answer:"""
        
        # Format chat history
        chat_history_text = ""
        if chat_history:
            for msg in chat_history[-5:]:  # Last 5 messages for context
                role = msg.get("role", "user")
                content = msg.get("content", "")
                chat_history_text += f"{role.capitalize()}: {content}\n"
        
        # Create the full prompt
        full_prompt = prompt_template.format(
            context=context,
            chat_history=chat_history_text,
            question=question
        )
        
        # Extract unique sources
        sources = []
        seen_sources = set()
        for doc in relevant_docs:
            source_key = f"{doc['source']}_{doc['page']}"
            if source_key not in seen_sources:
                sources.append({
                    "source": doc['source'],
                    "page": doc['page']
                })
                seen_sources.add(source_key)
        
        # Get images for the relevant pages
        all_images = self.pdf_processor.get_images_for_sources(sources)
        
        # Stream response from LLM immediately (don't wait for image filtering)
        full_answer = ""
        images = []  # Will be populated during streaming
        
        # Start streaming immediately
        for chunk in self.llm.stream(full_prompt):
            content = chunk.content
            full_answer += content
            yield {
                "answer_chunk": content,
                "answer": full_answer,
                "sources": sources,
                "images": [],  # Empty during streaming
                "done": False
            }
        
        # Filter images after streaming completes (non-blocking for user)
        if filter_images and all_images:
            images = self.filter_relevant_images(question, all_images, context, full_answer)
        else:
            images = all_images
        
        # Final message with complete answer and filtered images
        yield {
            "answer": full_answer,
            "sources": sources,
            "images": images,
            "done": True
        }
    
    def filter_relevant_images(self, question, images, context="", answer=""):
        """
        Use LLM to filter images and return only those relevant to the question
        
        Args:
            question: User's question
            images: List of image dictionaries with 'path', 'caption', 'page', 'source'
            context: Optional context text to help determine relevance
            answer: The actual answer generated by the LLM
        
        Returns:
            List of relevant images, empty list if none are relevant
        """
        if not images:
            return []
        
        # Build image list for LLM
        image_list_text = []
        for idx, img in enumerate(images):
            caption = img.get("caption", "")
            page = img.get("page", 0)
            source = img.get("source", "")
            if not caption or caption == "No caption detected":
                caption = f"Image from page {page}"
            image_list_text.append(f"Image {idx + 1}: {caption} (Page {page}, Source: {source})")
        
        images_text = "\n".join(image_list_text)
        
        # Create prompt for LLM to filter images - now using the actual answer
        filter_prompt = f"""You are an expert at determining image relevance. Your task is to identify which images would be MOST HELPFUL to show to a user based on their question and the answer provided.

USER QUESTION:
{question}

ANSWER PROVIDED:
{answer}

AVAILABLE IMAGES:
{images_text}

INSTRUCTIONS:
1. Read the user's question carefully
2. Review the answer that was provided to the user
3. For each image, determine if showing it would ADD VALUE to the answer
4. An image is relevant ONLY if it:
   - Directly illustrates concepts mentioned in the answer
   - Contains data, charts, or diagrams referenced in the answer
   - Shows visual examples of what the answer describes
   - Contains information that complements the textual answer
5. An image is NOT relevant if:
   - Its caption is unrelated to the question/answer
   - It's a generic image that doesn't add specific value
   - The answer doesn't reference or need visual support for that content

Return ONLY the numbers of HIGHLY RELEVANT images (comma-separated like "1, 3").
If NO images are truly relevant or helpful, return "NONE".
Be selective - only return images that genuinely enhance the answer.

Relevant image numbers:"""
        
        try:
            # Get LLM response
            response = self.llm.invoke(filter_prompt)
            result = response.content.strip().upper()
            
            # Parse response
            if "NONE" in result or "NO" in result or not result:
                return []
            
            # Extract numbers
            numbers = re.findall(r'\d+', result)
            relevant_indices = [int(n) - 1 for n in numbers if int(n) - 1 < len(images)]
            
            # Return filtered images
            filtered_images = [images[i] for i in relevant_indices if 0 <= i < len(images)]
            return filtered_images
            
        except Exception as e:
            print(f"Error filtering images: {e}")
            # On error, return all images (fallback)
            return images
    
    def reset_memory(self):
        """Reset conversation memory"""
        # Memory is handled by Neo4j in the Streamlit app
        pass
