"""
Generador del HTML del dashboard
"""

from flask import Blueprint, request, Response
import logging

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint('dashboard', __name__)

# Importar configuración
from .config import COLORS, PRESSURE_CONFIGS


def get_dashboard_html():
    """Genera el HTML del dashboard"""
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>VitalDB Dashboard</title>
        <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container { 
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                overflow: hidden;
            }
            .header { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            .header h1 { font-size: 28px; margin-bottom: 10px; }
            .header p { opacity: 0.9; }
            .content { padding: 30px; }
            .selector { 
                margin-bottom: 30px;
                display: flex;
                align-items: center;
                gap: 15px;
            }
            .selector label { font-weight: 600; }
            .selector input {
                padding: 10px 15px;
                font-size: 16px;
                border: 2px solid #667eea;
                border-radius: 5px;
                width: 150px;
            }
            .selector select {
                padding: 10px 15px;
                font-size: 16px;
                border: 2px solid #667eea;
                border-radius: 5px;
                background: white;
                cursor: pointer;
                font-weight: 500;
            }
            .selector button {
                padding: 10px 20px;
                font-size: 16px;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-weight: 600;
            }
            .selector button:hover {
                background: #764ba2;
            }
            .spinner {
                display: none;
                width: 40px;
                height: 40px;
                border: 4px solid rgba(102, 126, 234, 0.1);
                border-top: 4px solid #667eea;
                border-radius: 50%;
                animation: spin 1s linear infinite;
            }
            .spinner.active {
                display: inline-block;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            .main-container {
                display: flex;
                gap: 20px;
                margin-bottom: 20px;
                align-items: flex-start;
                flex-wrap: wrap;
            }
            .chart-container {
                flex: 1;
                min-width: 100%;
                background: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                margin-bottom: 20px;
            }
            .stats-container {
                width: 100%;
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                margin-bottom: 20px;
            }
            .chart-container h3 { 
                margin-bottom: 15px;
                color: #333;
                font-size: 18px;
                font-weight: 600;
            }
            .stats-container h3 {
                margin-bottom: 15px;
                color: #333;
                font-size: 18px;
                font-weight: 600;
            }
            .chart { 
                width: 100%;
                height: 500px;
            }
            .stats {
                padding: 0;
                display: flex;
                gap: 15px;
                flex-wrap: wrap;
            }
            .patient-info-section {
                width: 100%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 15px;
            }
            .patient-info-section h4 {
                margin: 0 0 15px 0;
                font-size: 16px;
                font-weight: 700;
                display: flex;
                align-items: center;
                gap: 8px;
            }
            .patient-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 12px;
            }
            .patient-info-item {
                background: rgba(255, 255, 255, 0.15);
                padding: 10px 14px;
                border-radius: 8px;
                backdrop-filter: blur(10px);
            }
            .patient-info-item .label {
                font-size: 11px;
                opacity: 0.9;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                display: block;
                margin-bottom: 4px;
            }
            .patient-info-item .value {
                font-size: 16px;
                font-weight: 700;
                display: block;
            }
            .comorbidity-badges {
                display: flex;
                gap: 8px;
                flex-wrap: wrap;
                margin-top: 10px;
            }
            .comorbidity-badge {
                background: rgba(239, 68, 68, 0.2);
                border: 1px solid rgba(239, 68, 68, 0.5);
                color: #fee;
                padding: 4px 10px;
                border-radius: 12px;
                font-size: 11px;
                font-weight: 600;
            }
            .stat-item { 
                margin: 0;
                padding: 12px 16px;
                background: rgba(255, 255, 255, 0.9);
                border-left: 4px solid #667eea;
                border-radius: 6px;
                font-size: 13px;
                flex: 0 1 auto;
                box-shadow: 0 2px 6px rgba(0,0,0,0.08);
                transition: transform 0.2s ease;
            }
            .stat-item:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 10px rgba(0,0,0,0.12);
            }
            .stat-item b { color: #667eea; display: block; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; }
            .stat-item span { font-weight: 600; display: block; margin-top: 4px; color: #333; }
            .chart-bis {
                width: 100%;
                height: 600px;
            }
            .chart-spectrogram {
                width: 100%;
                height: 650px;
            }
            .chart-orchestra {
                width: 100%;
                height: 500px;
            }
            .loading { text-align: center; color: #999; padding: 20px; }
            .error { 
                background: #ffebee;
                color: #c62828;
                padding: 15px;
                border-radius: 5px;
                margin-bottom: 20px;
                display: none;
            }
            
            /* 🏷️ Estilos para etiquetado de zonas */
            .annotation-modal {
                display: none;
                position: fixed;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                background: white;
                padding: 25px;
                border-radius: 12px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.3);
                z-index: 10000;
                min-width: 400px;
            }
            .annotation-modal.active {
                display: block;
            }
            .modal-overlay {
                display: none;
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.5);
                z-index: 9999;
            }
            .modal-overlay.active {
                display: block;
            }
            .annotation-modal h3 {
                margin-top: 0;
                color: #667eea;
            }
            .annotation-modal input, .annotation-modal textarea {
                width: 100%;
                padding: 10px;
                margin: 10px 0;
                border: 2px solid #ddd;
                border-radius: 6px;
                font-size: 14px;
                box-sizing: border-box;
            }
            .annotation-modal textarea {
                min-height: 80px;
                resize: vertical;
            }
            .annotation-modal button {
                padding: 10px 20px;
                margin: 5px;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 14px;
                font-weight: 600;
            }
            .annotation-modal .btn-save {
                background: #667eea;
                color: white;
            }
            .annotation-modal .btn-cancel {
                background: #ddd;
                color: #333;
            }
            .annotation-controls {
                margin: 15px 0;
                padding: 15px;
                background: #f8f9fa;
                border-radius: 8px;
                display: flex;
                gap: 10px;
                align-items: center;
                flex-wrap: wrap;
            }
            .annotation-controls button {
                padding: 8px 16px;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 13px;
                font-weight: 600;
                transition: all 0.2s;
            }
            .annotation-controls .btn-toggle {
                background: #667eea;
                color: white;
            }
            .annotation-controls .btn-toggle.active {
                background: #ef4444;
            }
            .annotation-controls .btn-clear {
                background: #f59e0b;
                color: white;
            }
            .annotation-controls .btn-manage {
                background: #10b981;
                color: white;
            }
            .annotation-controls .btn-manage:hover {
                background: #059669;
            }
            .annotation-info {
                flex: 1;
                font-size: 13px;
                color: #666;
            }
        </style>
    </head>
    <body>
        <!-- Modal para anotaciones -->
        <div class="modal-overlay" id="annotationOverlay"></div>
        <div class="annotation-modal" id="annotationModal">
            <h3>🏷️ Etiquetar Zona</h3>
            <p><strong>Rango:</strong> <span id="annotationRange"></span></p>
            <input type="text" id="annotationTitle" placeholder="Título de la etiqueta (ej: Inducción)">
            <textarea id="annotationText" placeholder="Descripción opcional..."></textarea>
            <div>
                <button class="btn-save" onclick="saveAnnotation()">Guardar</button>
                <button class="btn-cancel" onclick="closeAnnotationModal()">Cancelar</button>
            </div>
        </div>
        
        <div class="container">
            
            
            <div class="content">
                <div class="error" id="error-msg"></div>
                
                <div class="selector">
                    <label>Caso:</label>
                    <input type="number" id="customCaseInput" min="1" placeholder="Ingresa número de caso" value="2">
                    <label>Tiempo (seg):</label>
                    <input type="number" id="timeLimitInput" min="100" max="50000" step="100" placeholder="Tiempo en segundos" value="700" style="width: 120px;">
                    <button onclick="loadCustomCase()">Cargar</button>
                    <div class="spinner" id="loadingSpinner"></div>
                </div>
                
                <!-- 🏷️ Controles de anotación -->
                <div class="annotation-controls">
                    <button class="btn-toggle" id="annotationToggle" onclick="toggleAnnotationMode()">
                        📝 Activar Etiquetado
                    </button>
                    <button class="btn-clear" onclick="clearAnnotations()">
                        🗑️ Borrar Etiquetas
                    </button>
                    <button class="btn-manage" onclick="window.location.href='/annotations'">
                        🏷️ Gestionar Etiquetas
                    </button>
                    <div class="annotation-info">
                        <span id="annotationStatus">Modo etiquetado: <strong>Inactivo</strong></span>
                    </div>
                </div>
                
                <div class="stats-container">
                    <h3>📊 Estadísticas</h3>
                    <div class="stats" id="stats">
                        <div class="loading">Cargando...</div>
                    </div>
                </div>
                
                <div class="chart-container">
                    <h3>� Vitales Monitoreados</h3>
                    <div class="chart" id="chart-full">
                        <div class="loading">Cargando...</div>
                    </div>
                </div>
                

                
                <div class="chart-container">
                    <h3>🌊 Análisis Espectral EEG (Ondas Cerebrales)</h3>
                    <div class="chart-spectrogram" id="chart-spectrogram">
                        <div class="loading">Calculando espectrograma...</div>
                    </div>
                </div>
                
                <div class="chart-container">
                    <h3>💉 Concentraciones TCI (Target Controlled Infusion)</h3>
                    <div class="chart-orchestra" id="chart-orchestra">
                        <div class="loading">Cargando datos Orchestra...</div>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            // Configuración de presión
            const PRESSURE_CONFIG = """ + str(PRESSURE_CONFIGS) + """;
            
            // 🚀 Caché en memoria para evitar llamadas redundantes a la API
            const dataCache = {
                vitals: {},      // { "caseId_timeLimit": data }
                bis: {},         // { "caseId_timeLimit": data }
                etco2: {},       // { "caseId_timeLimit": data }
                eeg: {},         // { "caseId_timeLimit": data }
                orchestra: {}    // { "caseId_timeLimit": data }
            };
            
            // 🏷️ Sistema de anotaciones
            const STORAGE_KEY = 'vitaldb_annotations';
            let annotationMode = false;
            let annotations = [];  // { caseId, chartId, x0, x1, title, text, color }
            let currentSelection = null;
            let currentChartId = null;
            let currentCaseId = null;
            
            // Cargar anotaciones guardadas al inicio
            function loadStoredAnnotations() {
                const stored = localStorage.getItem(STORAGE_KEY);
                if (stored) {
                    annotations = JSON.parse(stored);
                }
            }
            
            function saveAnnotationsToStorage() {
                localStorage.setItem(STORAGE_KEY, JSON.stringify(annotations));
                // Disparar evento para sincronizar con otras pestañas
                window.dispatchEvent(new Event('storage'));
            }
            
            // Escuchar cambios desde la página de gestión
            window.addEventListener('storage', (e) => {
                if (e.key === STORAGE_KEY) {
                    loadStoredAnnotations();
                    renderStoredAnnotations();
                }
            });
            
            loadStoredAnnotations();
            
            function getCacheKey(caseId, timeLimit) {
                return caseId + '_' + timeLimit;
            }
            
            function toggleAnnotationMode() {
                annotationMode = !annotationMode;
                const btn = document.getElementById('annotationToggle');
                const status = document.getElementById('annotationStatus');
                
                if (annotationMode) {
                    btn.classList.add('active');
                    btn.textContent = '🛑 Desactivar Etiquetado';
                    status.innerHTML = 'Modo etiquetado: <strong style="color: #ef4444;">Activo</strong> - Arrastra en cualquier gráfico';
                    enableAnnotationOnCharts();
                } else {
                    btn.classList.remove('active');
                    btn.textContent = '📝 Activar Etiquetado';
                    status.innerHTML = 'Modo etiquetado: <strong>Inactivo</strong>';
                }
            }
            
            function enableAnnotationOnCharts() {
                // Activar dragmode en todos los gráficos Plotly
                const chartIds = ['chart-full', 'chart-bis', 'chart-spectrogram', 'chart-orchestra'];
                chartIds.forEach(id => {
                    const chartDiv = document.getElementById(id);
                    if (chartDiv && chartDiv.data) {
                        Plotly.relayout(id, { dragmode: 'select' });
                        
                        // Listener para selección
                        chartDiv.on('plotly_selected', (eventData) => {
                            if (!annotationMode || !eventData || !eventData.range) return;
                            
                            const xRange = eventData.range.x;
                            if (xRange && xRange.length === 2) {
                                currentChartId = id;
                                currentSelection = {
                                    x0: Math.min(xRange[0], xRange[1]),
                                    x1: Math.max(xRange[0], xRange[1])
                                };
                                openAnnotationModal();
                            }
                        });
                    }
                });
            }
            
            function openAnnotationModal() {
                document.getElementById('annotationOverlay').classList.add('active');
                document.getElementById('annotationModal').classList.add('active');
                document.getElementById('annotationRange').textContent = 
                    currentSelection.x0.toFixed(2) + ' - ' + currentSelection.x1.toFixed(2);
                document.getElementById('annotationTitle').value = '';
                document.getElementById('annotationText').value = '';
            }
            
            function closeAnnotationModal() {
                document.getElementById('annotationOverlay').classList.remove('active');
                document.getElementById('annotationModal').classList.remove('active');
                currentSelection = null;
                currentChartId = null;
            }
            
            function saveAnnotation() {
                const title = document.getElementById('annotationTitle').value.trim();
                const text = document.getElementById('annotationText').value.trim();
                
                if (!title) {
                    alert('Por favor ingresa un título para la etiqueta');
                    return;
                }
                
                // Crear anotación con caseId
                const annotation = {
                    caseId: currentCaseId,
                    chartId: currentChartId,
                    x0: currentSelection.x0,
                    x1: currentSelection.x1,
                    title: title,
                    text: text,
                    color: getRandomColor(),
                    createdAt: new Date().toISOString()
                };
                
                annotations.push(annotation);
                saveAnnotationsToStorage();
                renderAnnotation(annotation);
                closeAnnotationModal();
            }
            
            function renderAnnotation(annotation) {
                const chartDiv = document.getElementById(annotation.chartId);
                if (!chartDiv || !chartDiv.layout) return;
                
                // Agregar shape (rectángulo de fondo)
                const newShape = {
                    type: 'rect',
                    xref: 'x',
                    yref: 'paper',
                    x0: annotation.x0,
                    x1: annotation.x1,
                    y0: 0,
                    y1: 1,
                    fillcolor: annotation.color,
                    opacity: 0.2,
                    line: { width: 2, color: annotation.color }
                };
                
                // Agregar anotación de texto
                const newAnnotation = {
                    x: (annotation.x0 + annotation.x1) / 2,
                    y: 0.95,
                    xref: 'x',
                    yref: 'paper',
                    text: '<b>' + annotation.title + '</b>',
                    showarrow: false,
                    font: { size: 12, color: '#000' },
                    bgcolor: 'rgba(255,255,255,0.8)',
                    bordercolor: annotation.color,
                    borderwidth: 2,
                    borderpad: 4
                };
                
                const currentShapes = chartDiv.layout.shapes || [];
                const currentAnnotations = chartDiv.layout.annotations || [];
                
                Plotly.relayout(annotation.chartId, {
                    shapes: [...currentShapes, newShape],
                    annotations: [...currentAnnotations, newAnnotation]
                });
            }
            
            function clearAnnotations() {
                if (!confirm('¿Borrar todas las etiquetas del caso actual?')) return;
                
                // Filtrar para mantener solo las de otros casos
                annotations = annotations.filter(a => a.caseId !== currentCaseId);
                saveAnnotationsToStorage();
                
                const chartIds = ['chart-full', 'chart-bis', 'chart-spectrogram', 'chart-orchestra'];
                
                chartIds.forEach(id => {
                    const chartDiv = document.getElementById(id);
                    if (chartDiv && chartDiv.layout) {
                        // Mantener shapes originales (bandas normales, etc)
                        const originalShapes = (chartDiv.layout.shapes || []).filter(s => !s.fillcolor);
                        const originalAnnotations = (chartDiv.layout.annotations || []).filter(a => !a.bordercolor);
                        
                        Plotly.relayout(id, {
                            shapes: originalShapes,
                            annotations: originalAnnotations
                        });
                    }
                });
            }
            
            // Renderizar anotaciones almacenadas para el caso actual
            function renderStoredAnnotations() {
                if (!currentCaseId) return;
                
                const caseAnnotations = annotations.filter(a => a.caseId === currentCaseId);
                caseAnnotations.forEach(ann => renderAnnotation(ann));
            }
            
            function getRandomColor() {
                const colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6'];
                return colors[Math.floor(Math.random() * colors.length)];
            }
            
            // Cerrar modal al hacer click en overlay
            document.getElementById('annotationOverlay').addEventListener('click', closeAnnotationModal);
            
            function loadPatientInfo(caseId) {
                fetch('/api/patient/case/' + caseId)
                    .then(r => r.json())
                    .then(data => {
                        if (data.success && data.patient_info) {
                            const p = data.patient_info;
                            let patientHtml = '<div class="patient-info-section">';
                            patientHtml += '<h4>👤 Información del Paciente - Caso ' + caseId + '</h4>';
                            patientHtml += '<div class="patient-grid">';
                            
                            // Edad
                            if (p.age) {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Edad</span>';
                                patientHtml += '<span class="value">' + p.age + ' años</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Sexo
                            if (p.sex && p.sex !== 'N/A') {
                                const sexIcon = p.sex === 'M' ? '♂️' : p.sex === 'F' ? '♀️' : '⚥';
                                const sexText = p.sex === 'M' ? 'Masculino' : p.sex === 'F' ? 'Femenino' : p.sex;
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Sexo</span>';
                                patientHtml += '<span class="value">' + sexIcon + ' ' + sexText + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Altura
                            if (p.height) {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Altura</span>';
                                patientHtml += '<span class="value">' + p.height + ' cm</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Peso
                            if (p.weight) {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Peso</span>';
                                patientHtml += '<span class="value">' + p.weight + ' kg</span>';
                                patientHtml += '</div>';
                            }
                            
                            // BMI
                            if (p.bmi) {
                                let bmiCategory = '';
                                if (p.bmi < 18.5) bmiCategory = ' (Bajo peso)';
                                else if (p.bmi < 25) bmiCategory = ' (Normal)';
                                else if (p.bmi < 30) bmiCategory = ' (Sobrepeso)';
                                else bmiCategory = ' (Obesidad)';
                                
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">IMC (BMI)</span>';
                                patientHtml += '<span class="value">' + p.bmi + bmiCategory + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // ASA
                            if (p.asa && p.asa !== 'N/A') {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">ASA</span>';
                                patientHtml += '<span class="value">ASA ' + p.asa + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Tipo de cirugía
                            if (p.optype && p.optype !== 'N/A') {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Tipo de Cirugía</span>';
                                patientHtml += '<span class="value">' + p.optype + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Nombre de la operación
                            if (p.opname && p.opname !== 'N/A') {
                                patientHtml += '<div class="patient-info-item" style="grid-column: 1 / -1;">';
                                patientHtml += '<span class="label">🏥 Procedimiento</span>';
                                patientHtml += '<span class="value">' + p.opname + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Departamento
                            if (p.department && p.department !== 'N/A') {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Departamento</span>';
                                patientHtml += '<span class="value">' + p.department + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Abordaje
                            if (p.approach && p.approach !== 'N/A') {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Abordaje</span>';
                                patientHtml += '<span class="value">' + p.approach + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Posición
                            if (p.position && p.position !== 'N/A') {
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Posición</span>';
                                patientHtml += '<span class="value">' + p.position + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            // Emergencia/Electiva
                            if (p.emop && p.emop !== 'N/A') {
                                const emopText = p.emop === 'Elective' ? '📅 Electiva' : '🚨 Emergencia';
                                patientHtml += '<div class="patient-info-item">';
                                patientHtml += '<span class="label">Tipo</span>';
                                patientHtml += '<span class="value">' + emopText + '</span>';
                                patientHtml += '</div>';
                            }
                            
                            patientHtml += '</div>';
                            
                            // Comorbilidades
                            const comorbidities = [];
                            if (p.preop_dm) comorbidities.push('Diabetes Mellitus');
                            if (p.preop_htn) comorbidities.push('Hipertensión');
                            if (p.preop_pvd) comorbidities.push('Enfermedad Vascular Periférica');
                            
                            if (comorbidities.length > 0) {
                                patientHtml += '<div style="margin-top: 12px;">';
                                patientHtml += '<div class="label" style="margin-bottom: 8px; opacity: 0.9;">⚕️ Comorbilidades Preoperatorias:</div>';
                                patientHtml += '<div class="comorbidity-badges">';
                                comorbidities.forEach(c => {
                                    patientHtml += '<span class="comorbidity-badge">' + c + '</span>';
                                });
                                patientHtml += '</div></div>';
                            }
                            
                            patientHtml += '</div>';
                            
                            // Insertar al inicio de la sección de estadísticas
                            const statsDiv = document.getElementById('stats');
                            statsDiv.innerHTML = patientHtml + statsDiv.innerHTML;
                        }
                    })
                    .catch(err => {
                        console.error('Error al cargar información del paciente:', err);
                    });
            }
            
            function showError(msg) {
                const el = document.getElementById('error-msg');
                el.textContent = msg;
                el.style.display = 'block';
                setTimeout(() => { el.style.display = 'none'; }, 5000);
            }
            
            function loadCase(caseId, timeLimit = 700) {
                // Establecer caso actual
                currentCaseId = caseId;
                
                // Mostrar spinner
                document.getElementById('loadingSpinner').classList.add('active');
                
                const cacheKey = getCacheKey(caseId, timeLimit);
                
                // 🏥 Cargar información demográfica del paciente
                loadPatientInfo(caseId);
                
                // Cargar vitales completos (HR + Presiones) con el timeLimit especificado
                fetch('/api/vitals/case/' + caseId + '/full?time_limit=' + timeLimit)
                    .then(r => r.json())
                    .then(vitalData => {
                        const signals = vitalData.data.signals;
                        
                        // Preparar datos para gráfica
                        const traces = [];
                        let statsHtml = '';
                        let hasPresure = false;
                        let hasETCO2 = false;
                        
                        // Función auxiliar para formatear valores null
                        const formatStat = (val) => val === null ? 'N/A' : val.toFixed(1);
                        
                        // Trace de HR
                        if (signals['Solar8000/HR'] && signals['Solar8000/HR'].stats.valid_points > 0) {
                            const hr = signals['Solar8000/HR'];
                            traces.push({
                                x: hr.time,
                                y: hr.values,
                                type: 'scatter',
                                mode: 'lines',
                                name: 'HR (bpm)',
                                line: { color: '#667eea', width: 2 },
                                yaxis: 'y1'
                            });
                            
                            const hrStats = hr.stats;
                            statsHtml += '<div class="stat-item"><b>HR Mín:</b> <span>' + formatStat(hrStats.min) + ' bpm</span></div>';
                            statsHtml += '<div class="stat-item"><b>HR Máx:</b> <span>' + formatStat(hrStats.max) + ' bpm</span></div>';
                            statsHtml += '<div class="stat-item"><b>HR Prom:</b> <span>' + formatStat(hrStats.mean) + ' bpm</span></div>';
                        }
                        
                        // Buscar TODAS las presiones disponibles y mostrarlas
                        const pressureOptions = [
                            { name: 'NIBP', sbp: 'Solar8000/NIBP_SBP', dbp: 'Solar8000/NIBP_DBP', mbp: 'Solar8000/NIBP_MBP', color: '#ff6b6b' },
                            { name: 'ART', sbp: 'Solar8000/ART_SBP', dbp: 'Solar8000/ART_DBP', mbp: 'Solar8000/ART_MBP', color: '#f59e0b' },
                            { name: 'SNUADC', sbp: 'SNUADC/ART', dbp: 'Solar8000/ART_DBP', mbp: 'Solar8000/ART_MBP', color: '#10b981' },
                            { name: 'EV1000', sbp: 'EV1000/ART_MBP', dbp: null, mbp: 'EV1000/ART_MBP', color: '#8b5cf6' }
                        ];
                        
                        // Iterar sobre TODAS las opciones de presión y graficar las disponibles
                        pressureOptions.forEach(option => {
                            if (signals[option.sbp] && signals[option.sbp].stats.valid_points > 0) {
                                const sbp = signals[option.sbp];
                                const dbp = option.dbp && signals[option.dbp] ? signals[option.dbp] : null;
                                
                                // Crear líneas verticales para esta fuente de presión
                                let xLines = [];
                                let yLines = [];
                                let mbpX = [];
                                let mbpY = [];
                                
                                let lastSBP = null;
                                let lastDBP = null;
                                const hOffset = 3;
                                
                                for (let i = 0; i < sbp.time.length; i++) {
                                    const t = sbp.time[i];
                                    const s = sbp.values[i];
                                    
                                    let d = null;
                                    if (dbp) {
                                        const dbpIdx = dbp.time.indexOf(t);
                                        if (dbpIdx >= 0) {
                                            d = dbp.values[dbpIdx];
                                        }
                                    }
                                    
                                    if (lastSBP === null || s !== lastSBP || d !== lastDBP) {
                                        if (d !== null) {
                                            // Línea horizontal superior (SBP)
                                            xLines.push(t - hOffset);
                                            yLines.push(s);
                                            xLines.push(t + hOffset);
                                            yLines.push(s);
                                            
                                            // Línea vertical central
                                            xLines.push(t);
                                            yLines.push(s);
                                            xLines.push(t);
                                            yLines.push(d);
                                            
                                            // Línea horizontal inferior (DBP)
                                            xLines.push(t - hOffset);
                                            yLines.push(d);
                                            xLines.push(t + hOffset);
                                            yLines.push(d);
                                            
                                            const mid = (s + d) / 2;
                                            mbpX.push(t);
                                            mbpY.push(mid);
                                        } else {
                                            // Solo SBP
                                            xLines.push(t - hOffset);
                                            yLines.push(s);
                                            xLines.push(t + hOffset);
                                            yLines.push(s);
                                            
                                            mbpX.push(t);
                                            mbpY.push(s);
                                        }
                                        
                                        xLines.push(null);
                                        yLines.push(null);
                                        
                                        lastSBP = s;
                                        lastDBP = d;
                                    }
                                }
                                
                                // Agregar trace para esta fuente de presión
                                if (xLines.length > 0) {
                                    traces.push({
                                        x: xLines,
                                        y: yLines,
                                        type: 'scatter',
                                        mode: 'lines',
                                        name: 'Presión ' + option.name,
                                        line: { color: option.color, width: 2 },
                                        yaxis: 'y2',
                                        hoverinfo: 'skip',
                                        showlegend: true
                                    });
                                    
                                    // Trace de puntos medios (MBP)
                                    if (mbpX.length > 0) {
                                        traces.push({
                                            x: mbpX,
                                            y: mbpY,
                                            type: 'scatter',
                                            mode: 'markers',
                                            name: 'MBP ' + option.name,
                                            marker: { 
                                                color: option.color,
                                                size: 6,
                                                symbol: 'circle'
                                            },
                                            yaxis: 'y2',
                                            hovertemplate: 'MBP ' + option.name + ': %{y:.1f} mmHg<extra></extra>'
                                        });
                                    }
                                    
                                    hasPresure = true;
                                    const sbpStats = sbp.stats;
                                    const dbpStats = dbp ? dbp.stats : {};
                                    statsHtml += '<div class="stat-item"><b>' + option.name + ' SBP:</b> <span>' + formatStat(sbpStats.min) + '-' + formatStat(sbpStats.max) + ' mmHg</span></div>';
                                    if (dbpStats.min !== undefined) {
                                        statsHtml += '<div class="stat-item"><b>' + option.name + ' DBP:</b> <span>' + formatStat(dbpStats.min) + '-' + formatStat(dbpStats.max) + ' mmHg</span></div>';
                                    }
                                }
                            }
                        });
                        
                        // Cargar ETCO2 (en paralelo, si existe)
                        // 🚀 Verificar caché primero
                        if (dataCache.etco2[cacheKey]) {
                            console.log('✓ Usando caché de ETCO2 para caso ' + caseId);
                            const etco2Data = dataCache.etco2[cacheKey];
                            if (etco2Data.etco2 && etco2Data.etco2.time && etco2Data.etco2.time.length > 0) {
                                const etco2 = etco2Data.etco2;
                                
                                traces.push({
                                    x: etco2.time,
                                    y: etco2.values,
                                    type: 'scatter',
                                    mode: 'lines+markers',
                                    name: 'ETCO2 (mmHg)',
                                    line: { color: '#ffd700', width: 2 },
                                    marker: { size: 5, color: '#ffd700' },
                                    yaxis: 'y3',
                                    hovertemplate: 'ETCO2: %{y:.1f} mmHg<br>Tiempo: %{x} s<extra></extra>'
                                });
                                
                                hasETCO2 = true;
                                const etco2Stats = etco2.stats;
                                statsHtml += '<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Mín:</b> <span>' + formatStat(etco2Stats.min) + ' mmHg</span></div>';
                                statsHtml += '<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Máx:</b> <span>' + formatStat(etco2Stats.max) + ' mmHg</span></div>';
                                statsHtml += '<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Prom:</b> <span>' + formatStat(etco2Stats.mean) + ' mmHg</span></div>';
                            }
                            renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml);
                        } else {
                            // Si no está en caché, hacer fetch
                            fetch('/api/etco2/case/' + caseId + '/full?time_limit=' + timeLimit)
                                .then(r => r.json())
                                .then(etco2Data => {
                                    // 🚀 Guardar en caché
                                    dataCache.etco2[cacheKey] = etco2Data;
                                    
                                    if (etco2Data.etco2 && etco2Data.etco2.time && etco2Data.etco2.time.length > 0) {
                                        const etco2 = etco2Data.etco2;
                                        
                                        traces.push({
                                            x: etco2.time,
                                            y: etco2.values,
                                            type: 'scatter',
                                            mode: 'lines+markers',
                                            name: 'ETCO2 (mmHg)',
                                            line: { color: '#ffd700', width: 2 },
                                            marker: { size: 5, color: '#ffd700' },
                                            yaxis: 'y3',
                                            hovertemplate: 'ETCO2: %{y:.1f} mmHg<br>Tiempo: %{x} s<extra></extra>'
                                        });
                                        
                                        hasETCO2 = true;
                                        const etco2Stats = etco2.stats;
                                        statsHtml += '<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Mín:</b> <span>' + formatStat(etco2Stats.min) + ' mmHg</span></div>';
                                        statsHtml += '<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Máx:</b> <span>' + formatStat(etco2Stats.max) + ' mmHg</span></div>';
                                        statsHtml += '<div class="stat-item" style="border-left-color: #ffd700;"><b>ETCO2 Prom:</b> <span>' + formatStat(etco2Stats.mean) + ' mmHg</span></div>';
                                        
                                        renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml);
                                    } else {
                                        renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml);
                                    }
                                })
                                .catch(err => {
                                    console.log("ETCO2 no disponible, renderizando sin ETCO2");
                                    renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml);
                                });
                        }
                        
                        // Cargar BIS en paralelo
                        loadBISChart(caseId, timeLimit);
                        
                        // Cargar Espectrograma EEG en paralelo
                        loadEEGSpectrogram(caseId, timeLimit);
                        
                        // Cargar Orchestra (TCI) en paralelo
                        loadOrchestraChart(caseId, timeLimit);
                    })
                    .catch(e => {
                        console.error('Error:', e);
                        showError('Error cargando vitales');
                    });
            }
            
            function loadBISChart(caseId, timeLimit = 700) {
                const cacheKey = getCacheKey(caseId, timeLimit);
                
                // 🚀 Verificar caché primero
                if (dataCache.bis[cacheKey]) {
                    console.log('✓ Usando caché de BIS para caso ' + caseId);
                    if (dataCache.bis[cacheKey].bis && dataCache.bis[cacheKey].bis.signals && Object.keys(dataCache.bis[cacheKey].bis.signals).length > 0) {
                        renderBISChart(caseId, dataCache.bis[cacheKey].bis);
                    } else {
                        document.getElementById('chart-bis').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">BIS no disponible para este caso</p>';
                    }
                    return;
                }
                
                // Si no está en caché, hacer fetch
                fetch('/api/bis/case/' + caseId + '/full?time_limit=' + timeLimit)
                    .then(r => r.json())
                    .then(bisData => {
                        // 🚀 Guardar en caché
                        dataCache.bis[cacheKey] = bisData;
                        
                        if (bisData.bis && bisData.bis.signals && Object.keys(bisData.bis.signals).length > 0) {
                            renderBISChart(caseId, bisData.bis);
                        } else {
                            document.getElementById('chart-bis').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">BIS no disponible para este caso</p>';
                        }
                    })
                    .catch(err => {
                        console.log("BIS no disponible");
                        document.getElementById('chart-bis').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">BIS no disponible para este caso</p>';
                    });
            }
            
            function renderBISChart(caseId, bisData) {
                const traces = [];
                const colors = {
                    'BIS/BIS': '#00d084',
                    'BIS/EEG1_WAV': '#8b5cf6',
                    'BIS/EEG2_WAV': '#ec4899',
                    'BIS/EMG': '#f59e0b',
                    'BIS/SEF': '#06b6d4',
                    'BIS/SQI': '#10b981',
                    'BIS/SR': '#ef4444'
                };
                
                // Crear traces para cada señal BIS
                Object.entries(bisData.signals).forEach(([signalName, signalData]) => {
                    const color = colors[signalName] || '#667eea';
                    traces.push({
                        x: signalData.time,
                        y: signalData.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: signalName.replace('BIS/', ''),
                        line: { color: color, width: 1.5 },
                        hovertemplate: signalName + ': %{y:.2f}<br>Tiempo: %{x} s<extra></extra>'
                    });
                });
                
                const layout = {
                    title: 'Caso ' + caseId + ' - Señales BIS',
                    xaxis: { title: 'Tiempo (segundos)' },
                    yaxis: { title: 'Amplitud' },
                    margin: { l: 60, r: 60, t: 40, b: 50 },
                    responsive: true,
                    hovermode: 'x unified',
                    height: 600
                };
                
                Plotly.newPlot('chart-bis', traces, layout);
            }
            function renderChart(caseId, traces, hasPresure, hasETCO2, statsHtml) {
                        // Ocultar spinner cuando se renderiza
                        document.getElementById('loadingSpinner').classList.remove('active');
                        
                        // Layout con múltiples ejes Y
                        const layout = {
                            title: 'Caso ' + caseId + ' - Vitales' + (hasPresure ? ' (HR, Presiones' : ' (HR') + (hasETCO2 ? ', ETCO2' : '') + (hasPresure || hasETCO2 ? ')' : ''),
                            xaxis: { title: 'Tiempo (segundos)' },
                            yaxis: { 
                                title: 'HR (bpm)',
                                titlefont: { color: '#667eea' },
                                tickfont: { color: '#667eea' }
                            },
                            margin: { l: 60, r: 120, t: 40, b: 50 },
                            responsive: true,
                            hovermode: 'x unified',
                            shapes: []
                        };
                        
                        // Añadir segundo eje Y para presiones
                        if (hasPresure) {
                            layout.yaxis2 = {
                                title: 'Presión (mmHg)',
                                titlefont: { color: '#ff6b6b' },
                                tickfont: { color: '#ff6b6b' },
                                overlaying: 'y',
                                side: 'right'
                            };
                            
                            // Obtener rango de tiempo para las bandas
                            let minTime = Infinity, maxTime = -Infinity;
                            for (let trace of traces) {
                                if (trace.x && trace.x.length > 0) {
                                    minTime = Math.min(minTime, ...trace.x.filter(x => x !== null));
                                    maxTime = Math.max(maxTime, ...trace.x.filter(x => x !== null));
                                }
                            }
                            
                            if (minTime !== Infinity) {
                                // Banda para SBP (verde claro - normal)
                                layout.shapes.push({
                                    type: 'rect',
                                    xref: 'paper',
                                    yref: 'y2',
                                    x0: 0,
                                    y0: PRESSURE_CONFIG.sbp.mean - PRESSURE_CONFIG.sbp.sd,
                                    x1: 1,
                                    y1: PRESSURE_CONFIG.sbp.mean + PRESSURE_CONFIG.sbp.sd,
                                    fillcolor: 'rgba(34, 139, 34, 0.1)',
                                    line: { color: 'rgba(34Señales BIS, 139, 34, 0.3)', width: 1, dash: 'dash' },
                                    name: 'SBP Normal'
                                });
                                
                                // Banda para DBP (azul claro - normal)
                                layout.shapes.push({
                                    type: 'rect',
                                    xref: 'paper',
                                    yref: 'y2',
                                    x0: 0,
                                    y0: PRESSURE_CONFIG.dbp.mean - PRESSURE_CONFIG.dbp.sd,
                                    x1: 1,
                                    y1: PRESSURE_CONFIG.dbp.mean + PRESSURE_CONFIG.dbp.sd,
                                    fillcolor: 'rgba(65, 105, 225, 0.1)',
                                    line: { color: 'rgba(65, 105, 225, 0.3)', width: 1, dash: 'dot' },
                                    name: 'DBP Normal'
                                });
                                
                                // Banda para MBP (naranja claro - normal)
                                layout.shapes.push({
                                    type: 'rect',
                                    xref: 'paper',
                                    yref: 'y2',
                                    x0: 0,
                                    y0: PRESSURE_CONFIG.mbp.mean - PRESSURE_CONFIG.mbp.sd,
                                    x1: 1,
                                    y1: PRESSURE_CONFIG.mbp.mean + PRESSURE_CONFIG.mbp.sd,
                                    fillcolor: 'rgba(255, 140, 0, 0.1)',
                                    line: { color: 'rgba(255, 140, 0, 0.3)', width: 1, dash: 'dashdot' },
                                    name: 'MBP Normal'
                                });
                            }
                        }
                        
                        // Añadir tercer eje Y para ETCO2
                        if (hasETCO2) {
                            layout.yaxis3 = {
                                title: 'ETCO2 (mmHg)',
                                titlefont: { color: '#ffd700' },
                                tickfont: { color: '#ffd700' },
                                overlaying: 'y',
                                side: 'far right',
                                position: 0.95
                            };
                            
                            // Banda de referencia para ETCO2 (35-45 mmHg)
                            layout.shapes.push({
                                type: 'rect',
                                xref: 'paper',
                                yref: 'y3',
                                x0: 0,
                                y0: 35,
                                x1: 1,
                                y1: 45,
                                fillcolor: 'rgba(255, 215, 0, 0.1)',
                                line: { color: 'rgba(255, 215, 0, 0.3)', width: 1, dash: 'solid' },
                                name: 'ETCO2 Normal'
                            });
                        }
                        
                        Plotly.newPlot('chart-full', traces, layout);
                        document.getElementById('stats').innerHTML = statsHtml;
            }
            
            function loadEEGSpectrogram(caseId, timeLimit = 700) {
                // Primero cargar espectrograma
                fetch('/api/eeg/spectrogram/' + caseId + '?time_limit=' + timeLimit)
                    .then(r => r.json())
                    .then(data => {
                        if (data.spectrogram && data.spectrogram.bands) {
                            // Ahora cargar BIS para superponerlo
                            fetch('/api/bis/case/' + caseId + '/full?time_limit=' + timeLimit)
                                .then(r => r.json())
                                .then(bisData => {
                                    // Renderizar con ambos datos
                                    renderEEGSpectrogram(caseId, data.spectrogram, bisData.bis);
                                })
                                .catch(err => {
                                    console.log("BIS no disponible para espectrograma");
                                    renderEEGSpectrogram(caseId, data.spectrogram, null);
                                });
                        } else {
                            document.getElementById('chart-spectrogram').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Espectrograma EEG no disponible para este caso</p>';
                        }
                    })
                    .catch(err => {
                        console.log("Espectrograma no disponible");
                        document.getElementById('chart-spectrogram').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Espectrograma EEG no disponible</p>';
                    });
            }
            
            function renderEEGSpectrogram(caseId, spectroData, bisData) {
                const zValues = spectroData.z;  // Matriz de energía normalizada
                const frequencies = spectroData.frequencies;  // Eje Y (Hz)
                const times = spectroData.time;  // Eje X (segundos)
                const bands = spectroData.bands;  // Información de bandas
                
                // Crear líneas verticales para marcar bandas de frecuencia
                const shapes = [];
                const annotations = [];
                
                for (const [bandName, bandInfo] of Object.entries(bands)) {
                    const [freqMin, freqMax] = bandInfo.range;
                    const freqMid = (freqMin + freqMax) / 2;
                    
                    // Línea en frecuencia mínima
                    shapes.push({
                        type: 'line',
                        xref: 'paper',
                        yref: 'y',
                        x0: 0,
                        x1: 1,
                        y0: freqMin,
                        y1: freqMin,
                        line: { color: 'rgba(100, 100, 100, 0.3)', width: 1, dash: 'dot' }
                    });
                    
                    // Etiqueta de banda
                    annotations.push({
                        x: 0.02,
                        y: freqMid,
                        xref: 'paper',
                        yref: 'y',
                        text: bandInfo.label.split(' (')[0],  // Solo el nombre, sin Hz
                        showarrow: false,
                        font: { size: 10, color: '#666' },
                        align: 'left'
                    });
                }
                
                // Convertir tiempos a MINUTOS (como en el notebook de referencia)
                const timesMinutes = times.map(t => t / 60.0);
                
                // Array de traces (heatmap + BIS si está disponible)
                const traces = [];
                
                // Crear trace de heatmap real por frecuencia
                const heatmapTrace = {
                    z: zValues,
                    x: timesMinutes,  // Tiempo en MINUTOS
                    y: frequencies,
                    type: 'heatmap',
                    colorscale: 'Jet',  // Colormap 'jet' como en código de referencia
                    zmin: 0,  // Normalizado 0-1 (corresponde a -25 a 15 dB)
                    zmax: 1,
                    colorbar: {
                        title: 'Potencia<br>(dB)',
                        thickness: 20,
                        len: 0.8,
                        tickmode: 'array',
                        tickvals: [0, 0.25, 0.5, 0.75, 1],
                        ticktext: ['-25', '-15', '-5', '5', '15']  // Rango -25 a 15 dB
                    },
                    hovertemplate: '<b>Frecuencia:</b> %{y:.1f} Hz<br><b>Tiempo:</b> %{x:.2f} min<br><b>Potencia:</b> %{z:.3f}<extra></extra>'
                };
                traces.push(heatmapTrace);
                
                // 🎯 Agregar línea de BIS si está disponible
                if (bisData && bisData.signals && bisData.signals['BIS/BIS']) {
                    const bisSignal = bisData.signals['BIS/BIS'];
                    if (bisSignal.time && bisSignal.time.length > 0) {
                        // Convertir tiempo de BIS a minutos
                        const bisTimeMinutes = bisSignal.time.map(t => t / 60.0);
                        
                        // 🎯 ESCALAR BIS de [0-100] a [0-40] para que quepa en el rango de frecuencias
                        const bisScaled = bisSignal.values.map(v => (v / 100) * 40);
                        
                        traces.push({
                            x: bisTimeMinutes,
                            y: bisScaled,  // Valores escalados a 0-40
                            type: 'scatter',
                            mode: 'lines',
                            name: 'BIS (escalado)',
                            line: { color: '#ffffff', width: 3 },  // Blanco grueso para contrastar
                            yaxis: 'y',  // Mismo eje que frecuencias
                            hovertemplate: '<b>BIS:</b> %{customdata:.0f}<br><b>Tiempo:</b> %{x:.2f} min<extra></extra>',
                            customdata: bisSignal.values  // Valores originales para el hover
                        });
                    }
                }
                
                const layout = {
                    title: 'Caso ' + caseId + ' - Espectrograma EEG + BIS (Análisis de Ondas Cerebrales y Profundidad Anestésica)',
                    xaxis: { 
                        title: 'Tiempo (minutos)',
                        showgrid: true,
                        gridcolor: 'rgba(200, 200, 200, 0.2)',
                        domain: [0, 1]
                    },
                    yaxis: { 
                        title: 'Frecuencia (Hz) | BIS escalado (0-40 Hz = 0-100 BIS)',
                        showgrid: true,
                        gridcolor: 'rgba(200, 200, 200, 0.2)',
                        zeroline: false,
                        domain: [0, 1],
                        range: [0, 40]  // Rango fijo 0-40
                    },
                    margin: { l: 80, r: 100, t: 70, b: 60 },
                    height: 600,
                    responsive: true,
                    hovermode: 'closest',
                    shapes: shapes,
                    annotations: annotations
                };
                
                Plotly.newPlot('chart-spectrogram', traces, layout);
            }
            
            function loadOrchestraChart(caseId, timeLimit = 700) {
                const cacheKey = getCacheKey(caseId, timeLimit);
                
                // 🚀 Verificar caché primero
                if (dataCache.orchestra[cacheKey]) {
                    console.log('✓ Usando caché de Orchestra para caso ' + caseId);
                    if (dataCache.orchestra[cacheKey].orchestra && dataCache.orchestra[cacheKey].orchestra.time) {
                        renderOrchestraChart(caseId, dataCache.orchestra[cacheKey].orchestra);
                    } else {
                        document.getElementById('chart-orchestra').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Datos Orchestra no disponibles para este caso</p>';
                    }
                    return;
                }
                
                // Si no está en caché, hacer fetch
                fetch('/api/orchestra/case/' + caseId + '/full?time_limit=' + timeLimit)
                    .then(r => r.json())
                    .then(orchestraData => {
                        // 🚀 Guardar en caché
                        dataCache.orchestra[cacheKey] = orchestraData;
                        
                        if (orchestraData.orchestra && orchestraData.orchestra.time) {
                            renderOrchestraChart(caseId, orchestraData.orchestra);
                        } else {
                            document.getElementById('chart-orchestra').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Datos Orchestra no disponibles para este caso</p>';
                        }
                    })
                    .catch(err => {
                        console.log("Orchestra no disponible");
                        document.getElementById('chart-orchestra').innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">Datos Orchestra no disponibles para este caso</p>';
                    });
            }
            
            function renderOrchestraChart(caseId, orchestraData) {
                const traces = [];
                
                // Definir colores para cada fármaco/gas
                const colors = {
                    propofol: '#3b82f6',      // azul
                    remifentanil: '#ef4444',  // rojo
                    sevo_exp: '#10b981',      // verde
                    sevo_insp: '#6ee7b7',     // verde claro
                    des_exp: '#f59e0b',       // naranja
                    des_insp: '#fbbf24',      // naranja claro
                    dex2: '#8b5cf6',          // violeta
                    dex4: '#a78bfa'           // violeta claro
                };
                
                // Propofol Ce (μg/ml) - eje Y1
                if (orchestraData.propofol && orchestraData.propofol.valid_count > 0) {
                    traces.push({
                        x: orchestraData.propofol.time,
                        y: orchestraData.propofol.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Propofol Ce',
                        line: { color: colors.propofol, width: 2 },
                        yaxis: 'y1',
                        hovertemplate: 'Propofol: %{y:.2f} μg/ml<extra></extra>'
                    });
                }
                
                // Remifentanil Ce (ng/ml) - eje Y1 (mismo rango 0-6)
                if (orchestraData.remifentanil && orchestraData.remifentanil.valid_count > 0) {
                    traces.push({
                        x: orchestraData.remifentanil.time,
                        y: orchestraData.remifentanil.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Remifentanil Ce',
                        line: { color: colors.remifentanil, width: 2 },
                        yaxis: 'y1',
                        hovertemplate: 'Remifentanil: %{y:.2f} ng/ml<extra></extra>'
                    });
                }
                
                // Sevoflurano Expirado (%) - eje Y2
                if (orchestraData.sevoflurane_exp && orchestraData.sevoflurane_exp.valid_count > 0) {
                    traces.push({
                        x: orchestraData.sevoflurane_exp.time,
                        y: orchestraData.sevoflurane_exp.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Sevoflurano Exp',
                        line: { color: colors.sevo_exp, width: 2 },
                        yaxis: 'y2',
                        hovertemplate: 'Sevo Exp: %{y:.2f}%<extra></extra>'
                    });
                }
                
                // Sevoflurano Inspirado (%) - eje Y2
                if (orchestraData.sevoflurane_insp && orchestraData.sevoflurane_insp.valid_count > 0) {
                    traces.push({
                        x: orchestraData.sevoflurane_insp.time,
                        y: orchestraData.sevoflurane_insp.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Sevoflurano Insp',
                        line: { color: colors.sevo_insp, width: 1.5, dash: 'dot' },
                        yaxis: 'y2',
                        hovertemplate: 'Sevo Insp: %{y:.2f}%<extra></extra>'
                    });
                }
                
                // Desflurano Expirado (%) - eje Y2
                if (orchestraData.desflurane_exp && orchestraData.desflurane_exp.valid_count > 0) {
                    traces.push({
                        x: orchestraData.desflurane_exp.time,
                        y: orchestraData.desflurane_exp.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Desflurano Exp',
                        line: { color: colors.des_exp, width: 2 },
                        yaxis: 'y2',
                        hovertemplate: 'Des Exp: %{y:.2f}%<extra></extra>'
                    });
                }
                
                // Desflurano Inspirado (%) - eje Y2
                if (orchestraData.desflurane_insp && orchestraData.desflurane_insp.valid_count > 0) {
                    traces.push({
                        x: orchestraData.desflurane_insp.time,
                        y: orchestraData.desflurane_insp.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Desflurano Insp',
                        line: { color: colors.des_insp, width: 1.5, dash: 'dot' },
                        yaxis: 'y2',
                        hovertemplate: 'Des Insp: %{y:.2f}%<extra></extra>'
                    });
                }
                
                // Dexmedetomidina (μg/kg/h) - eje Y3
                if (orchestraData.dexmedetomidine2 && orchestraData.dexmedetomidine2.valid_count > 0) {
                    traces.push({
                        x: orchestraData.dexmedetomidine2.time,
                        y: orchestraData.dexmedetomidine2.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Dexmedetomidina',
                        line: { color: colors.dex2, width: 2 },
                        yaxis: 'y3',
                        hovertemplate: 'Dex: %{y:.2f} μg/kg/h<extra></extra>'
                    });
                }
                
                // Dexmedetomidina alternativa
                if (orchestraData.dexmedetomidine4 && orchestraData.dexmedetomidine4.valid_count > 0) {
                    traces.push({
                        x: orchestraData.dexmedetomidine4.time,
                        y: orchestraData.dexmedetomidine4.values,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Dex (alt)',
                        line: { color: colors.dex4, width: 1.5, dash: 'dash' },
                        yaxis: 'y3',
                        hovertemplate: 'Dex alt: %{y:.2f} μg/kg/h<extra></extra>'
                    });
                }
                
                const layout = {
                    title: 'Caso ' + caseId + ' - Fármacos TCI y Gases Anestésicos',
                    xaxis: { 
                        title: 'Tiempo (segundos)',
                        gridcolor: '#e5e7eb',
                        domain: [0, 1]
                    },
                    yaxis: { 
                        title: 'Propofol/Remifentanil (μg/ml, ng/ml)',
                        titlefont: { color: '#000' },
                        gridcolor: '#e5e7eb',
                        range: [0, 6],
                        zeroline: true,
                        domain: [0, 1]
                    },
                    yaxis2: {
                        title: 'Gases Anestésicos (%)',
                        titlefont: { color: '#10b981' },
                        tickfont: { color: '#10b981' },
                        overlaying: 'y',
                        side: 'right',
                        range: [0, 8],
                        zeroline: true,
                        position: 0.95
                    },
                    yaxis3: {
                        title: 'Dexmedetomidina (μg/kg/h)',
                        titlefont: { color: '#8b5cf6' },
                        tickfont: { color: '#8b5cf6' },
                        overlaying: 'y',
                        side: 'right',
                        range: [0, 2],
                        zeroline: true,
                        position: 1.0
                    },
                    hovermode: 'x unified',
                    legend: { 
                        x: 0.02, 
                        y: 0.98,
                        bgcolor: 'rgba(255,255,255,0.9)',
                        bordercolor: '#ddd',
                        borderwidth: 1
                    },
                    plot_bgcolor: '#f9fafb',
                    paper_bgcolor: 'white',
                    margin: { l: 70, r: 120, t: 50, b: 50 }
                };
                
                Plotly.newPlot('chart-orchestra', traces, layout);
                
                // 🏷️ Cargar anotaciones del caso después de renderizar todos los gráficos
                setTimeout(() => renderStoredAnnotations(), 500);
            }
            
            // Cargar lista de casos disponibles (opcional, para info)
            function loadAvailableCases() {
                fetch('/api/cases')
                    .then(r => r.json())
                    .then(data => {
                        console.log('Casos disponibles en VitalDB:', data.available_cases);
                    })
                    .catch(err => console.log('No se pudo cargar lista de casos'));
            }
            
            // Cargar caso personalizado
            function loadCustomCase() {
                const caseId = document.getElementById('customCaseInput').value;
                const timeLimit = document.getElementById('timeLimitInput').value;
                if (caseId && timeLimit) {
                    loadCase(caseId, parseInt(timeLimit));
                }
            }
            
            // Permitir Enter en inputs
            document.getElementById('customCaseInput').addEventListener('keypress', (e) => {
                if (e.key === 'Enter') loadCustomCase();
            });
            
            document.getElementById('timeLimitInput').addEventListener('keypress', (e) => {
                if (e.key === 'Enter') loadCustomCase();
            });
            
            // Cargar caso inicial (2) al abrir la página
            window.addEventListener('load', () => {
                loadAvailableCases();
                loadCase(2, 700);  // 700 segundos por defecto
            });
        </script>
    </body>
    </html>
    """
    return html


@dashboard_bp.route('/dashboard', methods=['GET'])
def dashboard():
    """Servir el dashboard HTML"""
    case_id = request.args.get('case', 2, type=int)
    html = get_dashboard_html()
    return Response(html, mimetype='text/html')


@dashboard_bp.route('/', methods=['GET'])
def index():
    """Redirige al dashboard"""
    return '<meta http-equiv="refresh" content="0;url=/dashboard" />'
# <div class="chart-container">
#     <h3>🧠 Señales BIS (Monitoreo de Consciencia)</h3>
#     <div class="chart-bis" id="chart-bis">
#         <div class="loading">Cargando señales BIS...</div>
#     </div>
# </div>