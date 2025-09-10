import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  timeout: 30000,
});

// Add response interceptor for error logging
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('❌ API Error:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      message: error.response?.data?.detail || error.message
    });
    return Promise.reject(error);
  }
);

export const uploadDocument = async (file) => {
  console.log(`🔄 Uploading document: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`);
  
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/documents/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  console.log('✅ Document uploaded successfully:', response.data);
  return response.data;
};

export const getDocument = async (documentId) => {
  const response = await api.get(`/documents/${documentId}`);
  return response.data;
};

export const deleteDocument = async (documentId) => {
  const response = await api.delete(`/documents/${documentId}`);
  return response.data;
};

export const startAnalysis = async (analysisRequest) => {
  console.log('🚀 Starting analysis with request:', analysisRequest);
  
  const response = await api.post('/analysis/start', analysisRequest);
  
  console.log('✅ Analysis started:', response.data);
  return response.data;
};

export const getAnalysisStatus = async (analysisId) => {
  const response = await api.get(`/analysis/${analysisId}/status`);
  return response.data;
};

export const getAnalysisResults = async (analysisId) => {
  console.log(`📊 Fetching results for analysis: ${analysisId}`);
  
  const response = await api.get(`/analysis/${analysisId}/results`);
  
  console.log('✅ Analysis results received:', {
    analysisId: response.data.analysis_id,
    status: response.data.status,
    totalDifferences: response.data.differences?.length,
    summary: response.data.summary
  });
  
  return response.data;
};

export const cancelAnalysis = async (analysisId) => {
  const response = await api.post(`/analysis/${analysisId}/cancel`);
  return response.data;
};

export const getAnalysisSummary = async (analysisId) => {
  const response = await api.get(`/results/${analysisId}/summary`);
  return response.data;
};

export const getAnalysisDifferences = async (analysisId) => {
  const response = await api.get(`/results/${analysisId}/differences`);
  return response.data;
};

export const getDocumentText = async (documentId) => {
  console.log(`📝 Fetching text for document: ${documentId}`);
  
  const response = await api.get(`/documents/${documentId}/text`);
  
  console.log('✅ Document text received:', {
    documentId: response.data.document_id,
    filename: response.data.filename,
    textLength: response.data.text_content?.length
  });
  
  return response.data;
};