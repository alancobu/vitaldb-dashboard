"""
Página de gestión de anotaciones/etiquetas
"""

from flask import Blueprint, render_template_string

annotations_bp = Blueprint('annotations', __name__)


@annotations_bp.route('/annotations', methods=['GET'])
def annotations_manager():
    """Página de gestión de anotaciones"""
    
    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Gestor de Etiquetas - VitalDB</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: #333;
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                overflow: hidden;
            }
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px 40px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            .header h1 {
                font-size: 32px;
                font-weight: 700;
            }
            .header .nav-links {
                display: flex;
                gap: 15px;
            }
            .header .nav-links a {
                color: white;
                text-decoration: none;
                padding: 10px 20px;
                background: rgba(255,255,255,0.2);
                border-radius: 8px;
                transition: all 0.3s;
            }
            .header .nav-links a:hover {
                background: rgba(255,255,255,0.3);
                transform: translateY(-2px);
            }
            .content {
                padding: 40px;
            }
            .toolbar {
                display: flex;
                gap: 15px;
                margin-bottom: 30px;
                flex-wrap: wrap;
                align-items: center;
            }
            .toolbar button {
                padding: 12px 24px;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.2s;
            }
            .btn-primary {
                background: #667eea;
                color: white;
            }
            .btn-primary:hover {
                background: #5568d3;
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
            }
            .btn-secondary {
                background: #f3f4f6;
                color: #333;
            }
            .btn-secondary:hover {
                background: #e5e7eb;
            }
            .btn-danger {
                background: #ef4444;
                color: white;
            }
            .btn-danger:hover {
                background: #dc2626;
            }
            .search-box {
                flex: 1;
                min-width: 300px;
            }
            .search-box input {
                width: 100%;
                padding: 12px 16px;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                font-size: 14px;
            }
            .search-box input:focus {
                outline: none;
                border-color: #667eea;
            }
            .stats-bar {
                display: flex;
                gap: 20px;
                margin-bottom: 30px;
                padding: 20px;
                background: #f8f9fa;
                border-radius: 12px;
            }
            .stat-item {
                flex: 1;
                text-align: center;
            }
            .stat-item .number {
                font-size: 32px;
                font-weight: 700;
                color: #667eea;
            }
            .stat-item .label {
                font-size: 13px;
                color: #666;
                margin-top: 5px;
            }
            .annotations-grid {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
                gap: 20px;
            }
            .annotation-card {
                background: white;
                border: 2px solid #e5e7eb;
                border-radius: 12px;
                padding: 20px;
                transition: all 0.3s;
                position: relative;
            }
            .annotation-card:hover {
                border-color: #667eea;
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                transform: translateY(-2px);
            }
            .annotation-card .color-bar {
                position: absolute;
                top: 0;
                left: 0;
                width: 6px;
                height: 100%;
                border-radius: 12px 0 0 12px;
            }
            .annotation-card .header-card {
                display: flex;
                justify-content: space-between;
                align-items: start;
                margin-bottom: 15px;
            }
            .annotation-card .title {
                font-size: 18px;
                font-weight: 700;
                color: #333;
                margin-bottom: 5px;
            }
            .annotation-card .case-info {
                font-size: 12px;
                color: #666;
                background: #f3f4f6;
                padding: 4px 10px;
                border-radius: 6px;
                display: inline-block;
            }
            .annotation-card .time-range {
                font-size: 14px;
                color: #667eea;
                font-weight: 600;
                margin: 10px 0;
            }
            .annotation-card .description {
                font-size: 14px;
                color: #666;
                line-height: 1.6;
                margin: 10px 0;
            }
            .annotation-card .chart-badge {
                display: inline-block;
                padding: 4px 10px;
                background: #e0e7ff;
                color: #667eea;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 600;
                margin-right: 8px;
            }
            .annotation-card .actions {
                display: flex;
                gap: 8px;
                margin-top: 15px;
                padding-top: 15px;
                border-top: 1px solid #e5e7eb;
            }
            .annotation-card .actions button {
                flex: 1;
                padding: 8px 12px;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.2s;
            }
            .btn-edit {
                background: #f3f4f6;
                color: #333;
            }
            .btn-edit:hover {
                background: #e5e7eb;
            }
            .btn-delete {
                background: #fee2e2;
                color: #ef4444;
            }
            .btn-delete:hover {
                background: #fecaca;
            }
            .empty-state {
                text-align: center;
                padding: 80px 20px;
                color: #999;
            }
            .empty-state .icon {
                font-size: 64px;
                margin-bottom: 20px;
            }
            .empty-state h3 {
                font-size: 24px;
                margin-bottom: 10px;
                color: #666;
            }
            .modal {
                display: none;
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.5);
                z-index: 9999;
                justify-content: center;
                align-items: center;
            }
            .modal.active {
                display: flex;
            }
            .modal-content {
                background: white;
                padding: 30px;
                border-radius: 12px;
                width: 90%;
                max-width: 600px;
                max-height: 90vh;
                overflow-y: auto;
            }
            .modal-content h2 {
                margin-bottom: 20px;
                color: #667eea;
            }
            .form-group {
                margin-bottom: 20px;
            }
            .form-group label {
                display: block;
                margin-bottom: 8px;
                font-weight: 600;
                color: #333;
            }
            .form-group input,
            .form-group textarea,
            .form-group select {
                width: 100%;
                padding: 12px;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                font-size: 14px;
            }
            .form-group input:focus,
            .form-group textarea:focus,
            .form-group select:focus {
                outline: none;
                border-color: #667eea;
            }
            .form-group textarea {
                min-height: 100px;
                resize: vertical;
            }
            .modal-actions {
                display: flex;
                gap: 10px;
                justify-content: flex-end;
                margin-top: 20px;
            }
            .filters {
                display: flex;
                gap: 15px;
                margin-bottom: 20px;
                flex-wrap: wrap;
            }
            .filters select {
                padding: 10px 16px;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                font-size: 14px;
                cursor: pointer;
            }
            .filters select:focus {
                outline: none;
                border-color: #667eea;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🏷️ Gestor de Etiquetas</h1>
                <div class="nav-links">
                    <a href="/dashboard">📊 Dashboard</a>
                </div>
            </div>
            
            <div class="content">
                <div class="toolbar">
                    <button class="btn-primary" onclick="openCreateModal()">
                        ➕ Nueva Etiqueta
                    </button>
                    <button class="btn-secondary" onclick="exportAnnotations()">
                        💾 Exportar JSON
                    </button>
                    <button class="btn-secondary" onclick="importAnnotations()">
                        📁 Importar JSON
                    </button>
                    <button class="btn-danger" onclick="clearAllAnnotations()">
                        🗑️ Borrar Todas
                    </button>
                    <div class="search-box">
                        <input type="text" id="searchInput" placeholder="🔍 Buscar etiquetas..." 
                               oninput="filterAnnotations()">
                    </div>
                </div>
                
                <div class="filters">
                    <select id="filterCase" onchange="filterAnnotations()">
                        <option value="">Todos los casos</option>
                    </select>
                    <select id="filterChart" onchange="filterAnnotations()">
                        <option value="">Todos los gráficos</option>
                        <option value="chart-full">Vitales</option>
                        <option value="chart-bis">BIS</option>
                        <option value="chart-spectrogram">Espectrograma</option>
                        <option value="chart-orchestra">Orchestra/TCI</option>
                    </select>
                    <select id="sortBy" onchange="sortAnnotations()">
                        <option value="recent">Más recientes</option>
                        <option value="oldest">Más antiguas</option>
                        <option value="case">Por caso</option>
                        <option value="title">Por título</option>
                    </select>
                </div>
                
                <div class="stats-bar">
                    <div class="stat-item">
                        <div class="number" id="totalCount">0</div>
                        <div class="label">Total Etiquetas</div>
                    </div>
                    <div class="stat-item">
                        <div class="number" id="casesCount">0</div>
                        <div class="label">Casos Etiquetados</div>
                    </div>
                    <div class="stat-item">
                        <div class="number" id="chartsCount">0</div>
                        <div class="label">Gráficos Activos</div>
                    </div>
                </div>
                
                <div class="annotations-grid" id="annotationsGrid">
                    <div class="empty-state">
                        <div class="icon">📋</div>
                        <h3>No hay etiquetas</h3>
                        <p>Crea tu primera etiqueta desde el dashboard o haciendo click en "Nueva Etiqueta"</p>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Modal para crear/editar etiqueta -->
        <div class="modal" id="annotationModal">
            <div class="modal-content">
                <h2 id="modalTitle">➕ Nueva Etiqueta</h2>
                <form id="annotationForm">
                    <div class="form-group">
                        <label>Caso *</label>
                        <input type="number" id="formCase" required min="1" placeholder="Número de caso">
                    </div>
                    <div class="form-group">
                        <label>Gráfico *</label>
                        <select id="formChart" required>
                            <option value="">Seleccionar gráfico</option>
                            <option value="chart-full">Vitales</option>
                            <option value="chart-bis">BIS</option>
                            <option value="chart-spectrogram">Espectrograma EEG</option>
                            <option value="chart-orchestra">Orchestra/TCI</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Rango de Tiempo (segundos o minutos) *</label>
                        <div style="display: flex; gap: 10px;">
                            <input type="number" id="formX0" required placeholder="Inicio" step="0.01" style="flex: 1;">
                            <input type="number" id="formX1" required placeholder="Fin" step="0.01" style="flex: 1;">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Título *</label>
                        <input type="text" id="formTitle" required placeholder="ej: Inducción Anestésica">
                    </div>
                    <div class="form-group">
                        <label>Descripción</label>
                        <textarea id="formText" placeholder="Detalles adicionales..."></textarea>
                    </div>
                    <div class="form-group">
                        <label>Color</label>
                        <select id="formColor">
                            <option value="#3b82f6">🔵 Azul</option>
                            <option value="#ef4444">🔴 Rojo</option>
                            <option value="#10b981">🟢 Verde</option>
                            <option value="#f59e0b">🟠 Naranja</option>
                            <option value="#8b5cf6">🟣 Morado</option>
                            <option value="#ec4899">💗 Rosa</option>
                            <option value="#14b8a6">🩵 Turquesa</option>
                        </select>
                    </div>
                </form>
                <div class="modal-actions">
                    <button class="btn-secondary" onclick="closeModal()">Cancelar</button>
                    <button class="btn-primary" onclick="saveAnnotation()">Guardar</button>
                </div>
            </div>
        </div>
        
        <input type="file" id="fileInput" accept=".json" style="display: none;" onchange="handleFileImport(event)">
        
        <script>
            // LocalStorage para persistencia
            const STORAGE_KEY = 'vitaldb_annotations';
            let annotations = [];
            let editingIndex = -1;
            
            // Cargar anotaciones al inicio
            loadAnnotations();
            
            function loadAnnotations() {
                const stored = localStorage.getItem(STORAGE_KEY);
                annotations = stored ? JSON.parse(stored) : [];
                renderAnnotations();
                updateStats();
                updateFilters();
            }
            
            function saveToStorage() {
                localStorage.setItem(STORAGE_KEY, JSON.stringify(annotations));
            }
            
            function renderAnnotations() {
                const grid = document.getElementById('annotationsGrid');
                const search = document.getElementById('searchInput').value.toLowerCase();
                const filterCase = document.getElementById('filterCase').value;
                const filterChart = document.getElementById('filterChart').value;
                
                let filtered = annotations.filter(a => {
                    const matchSearch = !search || 
                        a.title.toLowerCase().includes(search) || 
                        (a.text && a.text.toLowerCase().includes(search));
                    const matchCase = !filterCase || a.caseId == filterCase;
                    const matchChart = !filterChart || a.chartId == filterChart;
                    return matchSearch && matchCase && matchChart;
                });
                
                if (filtered.length === 0) {
                    grid.innerHTML = `
                        <div class="empty-state">
                            <div class="icon">📋</div>
                            <h3>No se encontraron etiquetas</h3>
                            <p>Prueba con otros filtros o crea una nueva etiqueta</p>
                        </div>
                    `;
                    return;
                }
                
                const chartNames = {
                    'chart-full': 'Vitales',
                    'chart-bis': 'BIS',
                    'chart-spectrogram': 'Espectrograma',
                    'chart-orchestra': 'Orchestra/TCI'
                };
                
                grid.innerHTML = filtered.map((ann, idx) => `
                    <div class="annotation-card">
                        <div class="color-bar" style="background: ${ann.color || '#667eea'};"></div>
                        <div class="header-card">
                            <div>
                                <div class="title">${ann.title}</div>
                                <span class="case-info">Caso ${ann.caseId || '?'}</span>
                            </div>
                        </div>
                        <div class="chart-badge">${chartNames[ann.chartId] || ann.chartId}</div>
                        <div class="time-range">⏱️ ${ann.x0.toFixed(2)} - ${ann.x1.toFixed(2)} ${ann.chartId === 'chart-spectrogram' ? 'min' : 's'}</div>
                        ${ann.text ? `<div class="description">${ann.text}</div>` : ''}
                        <div class="actions">
                            <button class="btn-edit" onclick="editAnnotation(${annotations.indexOf(ann)})">✏️ Editar</button>
                            <button class="btn-delete" onclick="deleteAnnotation(${annotations.indexOf(ann)})">🗑️ Eliminar</button>
                        </div>
                    </div>
                `).join('');
            }
            
            function updateStats() {
                document.getElementById('totalCount').textContent = annotations.length;
                
                const uniqueCases = new Set(annotations.map(a => a.caseId)).size;
                document.getElementById('casesCount').textContent = uniqueCases;
                
                const uniqueCharts = new Set(annotations.map(a => a.chartId)).size;
                document.getElementById('chartsCount').textContent = uniqueCharts;
            }
            
            function updateFilters() {
                const cases = [...new Set(annotations.map(a => a.caseId))].sort((a,b) => a-b);
                const caseSelect = document.getElementById('filterCase');
                caseSelect.innerHTML = '<option value="">Todos los casos</option>' +
                    cases.map(c => `<option value="${c}">Caso ${c}</option>`).join('');
            }
            
            function openCreateModal() {
                editingIndex = -1;
                document.getElementById('modalTitle').textContent = '➕ Nueva Etiqueta';
                document.getElementById('annotationForm').reset();
                document.getElementById('annotationModal').classList.add('active');
            }
            
            function closeModal() {
                document.getElementById('annotationModal').classList.remove('active');
                editingIndex = -1;
            }
            
            function saveAnnotation() {
                const caseId = parseInt(document.getElementById('formCase').value);
                const chartId = document.getElementById('formChart').value;
                const x0 = parseFloat(document.getElementById('formX0').value);
                const x1 = parseFloat(document.getElementById('formX1').value);
                const title = document.getElementById('formTitle').value.trim();
                const text = document.getElementById('formText').value.trim();
                const color = document.getElementById('formColor').value;
                
                if (!caseId || !chartId || isNaN(x0) || isNaN(x1) || !title) {
                    alert('Por favor completa todos los campos obligatorios');
                    return;
                }
                
                const annotation = {
                    caseId,
                    chartId,
                    x0: Math.min(x0, x1),
                    x1: Math.max(x0, x1),
                    title,
                    text,
                    color,
                    createdAt: new Date().toISOString()
                };
                
                if (editingIndex >= 0) {
                    annotations[editingIndex] = annotation;
                } else {
                    annotations.push(annotation);
                }
                
                saveToStorage();
                loadAnnotations();
                closeModal();
            }
            
            function editAnnotation(index) {
                const ann = annotations[index];
                editingIndex = index;
                
                document.getElementById('modalTitle').textContent = '✏️ Editar Etiqueta';
                document.getElementById('formCase').value = ann.caseId || '';
                document.getElementById('formChart').value = ann.chartId || '';
                document.getElementById('formX0').value = ann.x0;
                document.getElementById('formX1').value = ann.x1;
                document.getElementById('formTitle').value = ann.title;
                document.getElementById('formText').value = ann.text || '';
                document.getElementById('formColor').value = ann.color || '#667eea';
                
                document.getElementById('annotationModal').classList.add('active');
            }
            
            function deleteAnnotation(index) {
                if (!confirm('¿Eliminar esta etiqueta?')) return;
                annotations.splice(index, 1);
                saveToStorage();
                loadAnnotations();
            }
            
            function clearAllAnnotations() {
                if (!confirm('¿Borrar TODAS las etiquetas? Esta acción no se puede deshacer.')) return;
                annotations = [];
                saveToStorage();
                loadAnnotations();
            }
            
            function filterAnnotations() {
                renderAnnotations();
            }
            
            function sortAnnotations() {
                const sortBy = document.getElementById('sortBy').value;
                
                switch(sortBy) {
                    case 'recent':
                        annotations.sort((a,b) => new Date(b.createdAt) - new Date(a.createdAt));
                        break;
                    case 'oldest':
                        annotations.sort((a,b) => new Date(a.createdAt) - new Date(b.createdAt));
                        break;
                    case 'case':
                        annotations.sort((a,b) => (a.caseId || 0) - (b.caseId || 0));
                        break;
                    case 'title':
                        annotations.sort((a,b) => a.title.localeCompare(b.title));
                        break;
                }
                
                renderAnnotations();
            }
            
            function exportAnnotations() {
                const dataStr = JSON.stringify(annotations, null, 2);
                const dataBlob = new Blob([dataStr], {type: 'application/json'});
                const url = URL.createObjectURL(dataBlob);
                const link = document.createElement('a');
                link.href = url;
                link.download = 'vitaldb_annotations_' + new Date().toISOString().split('T')[0] + '.json';
                link.click();
            }
            
            function importAnnotations() {
                document.getElementById('fileInput').click();
            }
            
            function handleFileImport(event) {
                const file = event.target.files[0];
                if (!file) return;
                
                const reader = new FileReader();
                reader.onload = (e) => {
                    try {
                        const imported = JSON.parse(e.target.result);
                        if (Array.isArray(imported)) {
                            if (confirm(`Importar ${imported.length} etiquetas? Esto agregará a las existentes.`)) {
                                annotations.push(...imported);
                                saveToStorage();
                                loadAnnotations();
                            }
                        } else {
                            alert('Formato de archivo inválido');
                        }
                    } catch (err) {
                        alert('Error al leer el archivo: ' + err.message);
                    }
                };
                reader.readAsText(file);
            }
            
            // Sincronizar con dashboard si está en otra pestaña
            window.addEventListener('storage', (e) => {
                if (e.key === STORAGE_KEY) {
                    loadAnnotations();
                }
            });
        </script>
    </body>
    </html>
    """
    
    return html
