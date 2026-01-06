import json
import re
import requests

class RAGFlowAPI:
    def __init__(self, api_key, base_url="http://localhost:5680"): 
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def create_session(self, chat_id, session_name="default_session"):
        """
        Create a new session.
        
        Args:
            chat_id: The ID of the chat.
            session_name: Name of the session.
        
        Returns:
            session_id: The ID of the created session.
        """
        url = f"{self.base_url}/api/v1/chats/{chat_id}/sessions"
        data = {
            "name": session_name
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        
        if response.status_code == 200:
            response_data = response.json()
            if response_data.get("code") == 0:
                session_id = response_data["data"]["id"]
                print(f"Session created successfully: {session_id}")
                return session_id
            else:
                print(f"Failed to create session: {response_data}")
                return None
        else:
            print(f"Session creation request failed: {response.status_code}, {response.text}")
            return None

    def ask_question(self, chat_id, question, session_id=None, stream=False):
        """
        Send a question to the specified chat and get an answer.
        """
        url = f"{self.base_url}/api/v1/chats/{chat_id}/completions"
        
        data = {
            "question": question,
            "stream": stream
        }
        
        if session_id:
            data["session_id"] = session_id
        
        response = requests.post(url, headers=self.headers, json=data)
        
        if response.status_code == 200:
            if not response.text.strip():
                print("Error: API returned empty response")
                return None, None
            
            try:
                response_data = response.json()
            except json.JSONDecodeError as e:
                print(f"JSON decode error: {e}")
                print(f"Raw response: {response.text}")
                return None, None
            
            if response_data.get("code") == 0:
                data_content = response_data["data"]
                answer = data_content.get("answer", "")
                prompt = data_content.get("prompt", "")
                
                # Extract knowledge base content
                context_knowledge = prompt.split("### Query:")[0]
                
                return answer, context_knowledge
            else:
                print(f"API returned error: {response_data}")
                return None, None
        else:
            print(f"Question request failed: {response.status_code}")
            return None, None
    
    def retrieve_chunks(self, question, dataset_ids=None, page=1, page_size=60, 
                       similarity_threshold=0.2, vector_similarity_weight=0.3, 
                       top_k=1024, rerank_id="bge-reranker-v2-m3___VLLM", keyword=True, highlight=False, max_chunks=None, filter_references=True):
        """
        Retrieve text chunks from specified datasets.
        
        Args:
            question: User query or keywords.
            dataset_ids: List of dataset IDs to search.
            page: Page number for pagination, default is 1.
            page_size: Max chunks per page, default is 30.
            similarity_threshold: Minimum similarity score, default is 0.2.
            vector_similarity_weight: Weight for vector cosine similarity, default is 0.3.
            top_k: Number of chunks for vector cosine calculation, default is 1024.
            rerank_id: ID of the reranking model.
            keyword: Whether to enable keyword-based matching, default is False.
            highlight: Whether to highlight matched terms, default is False.
            max_chunks: Maximum number of chunks to return. If None, returns all retrieved chunks.
            filter_references: Whether to filter out chunks that look like references/bibliographies.
        
        Returns:
            list: List of content strings and list of reference IDs.
        """
        url = f"{self.base_url}/api/v1/retrieval"
        
        data = {
            "question": question,
            "page": page,
            "page_size": page_size,
            "similarity_threshold": similarity_threshold,
            "vector_similarity_weight": vector_similarity_weight,
            "top_k": top_k,
            "keyword": keyword,
            "highlight": highlight
        }
        
        if dataset_ids:
            data["dataset_ids"] = dataset_ids
        if rerank_id:
            data["rerank_id"] = rerank_id
        
        response = requests.post(url, headers=self.headers, json=data)
        
        if response.status_code == 200:
            try:
                response_data = response.json()
                if response_data.get("code") == 0:
                    chunks = response_data["data"].get("chunks", [])
                    total = response_data["data"].get("total", 0)
                    print(f"Successfully retrieved {total} chunks")
                    
                    # Filter reference-like chunks
                    if filter_references:
                        filtered_chunks = []
                        filtered_count = 0
                        for ch in chunks:
                            content = ch.get("content", "") or ""
                            if self._is_reference_like(content):
                                filtered_count += 1
                                continue
                            filtered_chunks.append(ch)
                        if filtered_count:
                            print(f"Filtered {filtered_count} reference-like chunks, kept {len(filtered_chunks)}")
                        
                        # Fallback: keep the first chunk if all were filtered to ensure context exists
                        if not filtered_chunks and chunks:
                            filtered_chunks = [chunks[0]]
                            print("All chunks filtered, falling back to keeping the first chunk")
                    else:
                        filtered_chunks = chunks

                    # Extract content and document IDs
                    content_list = [chunk.get("content", "") for chunk in filtered_chunks]
                    reference_list = [chunk.get("document_id", "") for chunk in filtered_chunks]
                    
                    # Limit maximum returned chunks
                    if max_chunks is not None and max_chunks > 0:
                        content_list = content_list[:max_chunks]
                        reference_list = reference_list[:max_chunks]
                        print(f"Returning top {len(content_list)} chunks")
                    
                    return content_list, reference_list
                else:
                    print(f"Retrieval failed: {response_data}")
                    return [],[]
            except json.JSONDecodeError as e:
                print(f"JSON decode error: {e}")
                print(f"Raw response: {response.text}")
                return [],[]
        else:
            print(f"Retrieval request failed: {response.status_code}, {response.text}")
            return [],[]

    def _is_reference_like(self, text: str) -> bool:
        """
        Determine if a text block looks like a "Reference/Bibliography" list.
        Checks for:
        - CNKI copyright/site patterns
        - Dense bracket numbers [9] [10]
        - Author names + abbreviation sequences
        - High density of DOI/URL/Year/Journal names
        - Chinese reference markers [J][M][C][D]
        - Serial patterns like Author. Year. Title. Journal Vol(Issue): Pages
        """
        if not text or not isinstance(text, str):
            return False
        t = text.strip()
        lower = t.lower()

        # Strong indicators: Copyright/Site info
        if ("china academic journal electronic publishing house" in lower and "all rights reserved" in lower) or ("cnki.net" in lower):
            return True

        lines = [ln.strip() for ln in t.splitlines() if ln.strip()]

        # Strong indicator: Reference list headers
        if any(re.match(r'^\s*(参考文献|文献目录|引用|Bibliography|References)\s*$', ln, re.IGNORECASE) for ln in lines):
            return True

        # Citation markers (brackets or numbered lists)
        bracket_line_flags = [bool(re.match(r'^\s*\[\d+\]\s+', ln)) or bool(re.match(r'^\s*［\d+］\s+', ln)) for ln in lines]
        numbered_line_flags = [bool(re.match(r'^\s*\d{1,3}\.\s+', ln)) for ln in lines]

        def _max_run(flags):
            run = max_run = 0
            for f in flags:
                if f:
                    run += 1
                    max_run = max(max_run, run)
                else:
                    run = 0
            return max_run

        max_bracket_run = _max_run(bracket_line_flags)
        max_numbered_run = _max_run(numbered_line_flags)

        bracket_start_lines = sum(1 for f in bracket_line_flags if f)
        numbered_start_lines = sum(1 for f in numbered_line_flags if f)

        # Extract all bracket numbers to check for consecutive sequences
        bracket_nums_all = re.findall(r'[\[\［]\s*(\d{1,4})\s*[\]\］]', t)
        nums = [int(n) for n in bracket_nums_all]

        def _longest_consecutive(nums_list):
            if not nums_list:
                return 0
            s = set(nums_list)
            max_run = 0
            for n in s:
                if (n - 1) not in s:
                    cur = n
                    run = 1
                    while (cur + 1) in s:
                        cur += 1
                        run += 1
                    max_run = max(max_run, run)
            return max_run

        max_consecutive_numbers = _longest_consecutive(nums)

        # Bibliographic features
        author_pat = re.compile(r'\b[A-Z][a-z]{1,}\s(?:[A-Z]\.?\s?){1,3}(?:,|\.)')
        author_count = len(author_pat.findall(t))
        
        doi_count = len(re.findall(r'\bdoi[:\s]', lower))
        url_count = len(re.findall(r'https?://', lower))
        year_count = len(re.findall(r'\b(19|20)\d{2}\b', t))
        cn_ref_markers = len(re.findall(r'\[[JMCDA]\]', t))

        journals = [
            'nature', 'science', 'pnas',
            'geophysical research letters',
            'environmental science', 'environmental science & technology',
            'nature communications', 'scientific reports',
            'journal of', 'acta', 'ecography', 'soil biology',
            'global biogeochemical cycles'
        ]
        journal_hits = sum(1 for j in journals if j in lower)

        url_doi_line_flags = [bool(re.match(r'^(https?://|doi:)', ln.lower())) for ln in lines]
        citation_line_count = (bracket_start_lines + numbered_start_lines + sum(1 for f in url_doi_line_flags if f))
        total_lines = len(lines)
        citation_ratio = (citation_line_count / total_lines) if total_lines > 0 else 0.0

        # Chinese specific patterns
        cn_item_seq_count = len(re.findall(r'[\u4e00-\u9fa5A-Za-z·]{2,}\s*[．.]\s*(?:19|20)\d{2}\s*[．.]', t))
        
        # Decision Logic
        if max_consecutive_numbers >= 6:
            return True
        if max_bracket_run >= 2 or max_numbered_run >= 2:
            return True
        if (bracket_start_lines + numbered_start_lines) >= 3 and (author_count >= 3 or journal_hits >= 2):
            return True
        if citation_ratio >= 0.3 and (author_count >= 3 or year_count >= 3 or journal_hits >= 2):
            return True
        if cn_item_seq_count >= 3:
            return True
        if cn_ref_markers >= 2 and year_count >= 2:
            return True

        return False

    def _has_image_caption(self, text: str) -> bool:
        if not text or not isinstance(text, str):
            return False
        t = text.strip()
        
        if re.search(r'(图表|图|fig(?:ure)?)', t, flags=re.IGNORECASE):
            return True
        
        patterns = [
            r'(?:^|\n)\s*(?:Figure|Fig\.?)\s*\d{1,3}\s*[:.\-–— ]',
            r'(?:^|\n)\s*图(?:表)?\s*\d{1,3}\s*[：:.、\-–— ]',
        ]
        for pat in patterns:
            if re.search(pat, t, flags=re.IGNORECASE):
                return True
        
        if re.search(r'(?:image|figure)\s+caption', t, flags=re.IGNORECASE):
            return True
        return False
