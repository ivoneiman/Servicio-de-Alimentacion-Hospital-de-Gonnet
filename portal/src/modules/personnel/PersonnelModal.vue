<!-- src/modules/personnel/PersonnelModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade" :duration="{ enter: 500, leave: 250 }">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 modal-overlay backdrop-blur-md overflow-y-auto">
        
        <!-- Contenedor del Modal -->
        <div class="modal-panel bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-2xl overflow-hidden text-hospital-text transform transition-all my-8">
          
          <!-- Encabezado  -->
          <header class="py-5 px-8 border-b border-hospital-border flex justify-between items-center transition-colors duration-300" :class="mode === 'delete' ? 'bg-red-950/80 light:bg-red-100' : 'bg-hospital-bar'">
            <div class="flex items-center gap-3">
              <div class="hdr-icon w-10 h-10 rounded-2xl flex items-center justify-center shadow-inner" :class="mode === 'delete' ? 'bg-red-900/50 light:bg-red-100 text-red-400 light:text-red-600' : 'bg-hospital-soft text-hospital-accent'">
                <i :class="[headerIcon, 'text-lg']"></i>
              </div>
              <div>
                <h3 class="text-hospital-strong font-bold text-lg tracking-tight m-0">{{ modalTitle }}</h3>
                <p class="text-xs text-hospital-subtle m-0">Complete la información requerida en el sistema</p>
              </div>
            </div>
            <button type="button" class="close-btn w-9 h-9 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <form @submit.prevent="handleSubmit">
            <div class="p-8 space-y-6 max-h-[75vh] overflow-y-auto custom-scrollbar">
              
              <!-- Mensaje para Baja / Eliminación -->
              <div v-if="mode === 'delete'" class="warn-box bg-red-950/50 light:bg-red-100 border border-red-900/60 light:border-red-300 p-5 rounded-2xl flex items-start gap-4 text-red-200 light:text-red-900 text-sm">
                <i class="warn-icon bi bi-exclamation-triangle-fill text-red-400 light:text-red-600 text-xl shrink-0 mt-0.5"></i>
                <div class="space-y-1">
                  <span class="font-bold text-hospital-strong block">Atención sobre la baja de personal</span>
                  <p class="m-0 text-red-300 light:text-red-700">{{ deleteMessage }}</p>
                </div>
              </div>

              <!-- Campos del Formulario (Crear / Editar) -->
              <div v-else class="stagger-in grid grid-cols-1 sm:grid-cols-2 gap-5">
                
                <!-- DNI -->
                <div class="field space-y-1.5">
                  <label for="dni" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">DNI <span class="text-hospital-accent">*</span></label>
                  <div class="flex gap-2">
                    <input
                      type="text"
                      id="dni"
                      v-model="form.dni"
                      :readonly="mode === 'edit'"
                      placeholder="Ej: 35123456"
                      required
                      class="w-full min-w-0 bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 disabled:opacity-50 transition-all placeholder:text-hospital-muted/50"
                    >
                    <!-- Completa el nombre desde el padrón (solo al crear); los campos siguen editables -->
                    <button
                      v-if="mode === 'create'"
                      type="button"
                      :disabled="buscandoDni"
                      title="Completar desde el padrón"
                      class="btn-fx shrink-0 px-4 py-2.5 text-sm font-medium text-hospital-subtle bg-transparent border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer active:scale-95 flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                      @click="completarDesdePadron"
                    >
                      <i :class="buscandoDni ? 'bi bi-arrow-repeat animate-spin' : 'bi bi-search'"></i>
                      {{ buscandoDni ? 'Buscando…' : 'Padrón' }}
                    </button>
                  </div>
                </div>

                <!-- Nombre Completo -->
                <div class="field space-y-1.5">
                  <label for="nombreCompleto" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">Nombre Completo <span class="text-hospital-accent">*</span></label>
                  <input 
                    type="text" 
                    id="nombreCompleto" 
                    v-model="form.nombreCompleto" 
                    placeholder="Ej: Juan Pérez"
                    required
                    class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all placeholder:text-hospital-muted/50"
                  >
                </div>

                <!-- Tipo de Personal -->
                <div class="field space-y-1.5">
                  <label for="tipo_id" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">Tipo de Personal <span class="text-hospital-accent">*</span></label>
                  <select 
                    id="tipo_id" 
                    v-model="form.tipo_id" 
                    @change="checkResidente"
                    required
                    class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer"
                  >
                    <option value="" disabled>Seleccione un tipo...</option>
                    <option v-for="tp in metadata.tipos_personal" :key="tp.id" :value="tp.id" class="bg-hospital-primary">
                      {{ tp.nombre }}
                    </option>
                  </select>
                </div>

                <!-- Sector -->
                <div class="field space-y-1.5">
                  <label for="sector_id" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">Sector</label>
                  <select 
                    id="sector_id" 
                    v-model="form.sector_id" 
                    :disabled="isResidente"
                    class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 disabled:opacity-40 transition-all cursor-pointer"
                  >
                    <option value="">Sin sector fijo (Residentes)</option>
                    <option v-for="sec in metadata.sectores" :key="sec.id" :value="sec.id" class="bg-hospital-primary">
                      {{ sec.nombre }}
                    </option>
                  </select>
                  <span class="helper text-[11px] block pl-1 transition-all duration-300" :class="isResidente ? 'text-hospital-accent translate-x-1' : 'text-hospital-muted'">Los residentes no requieren sector fijo asignado.</span>
                </div>

                <!-- Tipo de Menú -->
                <div class="field sm:col-span-2 space-y-1.5">
                  <label for="tipoMenu_id" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">Tipo de Menú <span class="text-hospital-accent">*</span></label>
                  <select 
                    id="tipoMenu_id" 
                    v-model="form.tipoMenu_id" 
                    required
                    class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer"
                  >
                    <option value="" disabled>Seleccione un menú...</option>
                    <option v-for="tm in metadata.tipos_menu" :key="tm.id" :value="tm.id" class="bg-hospital-primary">
                      {{ tm.nombre }}
                    </option>
                  </select>
                </div>

              </div>

            </div>

            <!-- Pie del Modal -->
            <footer class="py-4 px-8 bg-hospital-bar border-t border-hospital-border flex justify-end gap-3">
              <button type="button" class="btn-fx px-6 py-2.5 text-sm font-medium text-hospital-subtle bg-transparent border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer active:scale-95" @click="close">
                Cancelar
              </button>
              <button 

                type="submit" 
                class="btn-fx btn-submit relative overflow-hidden px-7 py-2.5 text-sm font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95 flex items-center gap-2"
                :class="mode === 'delete' ? 'btn-danger bg-red-600 text-white hover:bg-red-700 shadow-red-900/30' : 'btn-shine bg-hospital-accent text-hospital-on-accent hover:bg-hospital-accent-hover shadow-hospital-accent/20 hover:shadow-hospital-accent/40'"
              >
                <i :class="mode === 'delete' ? 'bi bi-trash-fill' : 'bi bi-check-lg'"></i>
                {{ submitButtonText }}
              </button>
            </footer>
          </form>
        </div>

      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted, onBeforeUnmount } from 'vue';
import padronService from '../../services/padronService';
import { useAvisos } from '../../stores/avisosStore';
import { leerError } from '../../utils/apiError';

const props = defineProps({
  isOpen: Boolean,
  mode: { type: String, default: 'create' }, 
  personaData: { type: Object, default: null },
  metadata: { type: Object, default: () => ({ tipos_personal: [], sectores: [], tipos_menu: [] }) }
});

const emit = defineEmits(['close', 'save']);

const form = reactive({
  dni: '',
  nombreCompleto: '',
  tipo_id: '',
  sector_id: '',
  tipoMenu_id: ''
});

const isResidente = ref(false);

const avisos = useAvisos();
const buscandoDni = ref(false);

// El padrón solo sugiere: completa el nombre y el usuario puede corregirlo antes de guardar
async function completarDesdePadron() {
  if (buscandoDni.value) return;
  const dni = String(form.dni || '').trim();
  if (!/^\d{7,8}$/.test(dni)) {
    avisos.advertencia('Ingresá un DNI de 7 u 8 dígitos para buscar.');
    return;
  }
  buscandoDni.value = true;
  try {
    const persona = await padronService.buscarPorDni(dni);
    form.nombreCompleto = `${persona.nombre} ${persona.apellido}`.trim();
    avisos.exito('Datos completados desde el padrón. Revisalos antes de guardar.');
  } catch (err) {
    avisos.error(leerError(err).mensaje);
  } finally {
    buscandoDni.value = false;
  }
}

watch(() => props.personaData, (val) => {
  if (val && (props.mode === 'edit' || props.mode === 'delete')) {
    form.dni = val.dni || '';
    form.nombreCompleto = val.nombreCompleto || '';
    form.tipo_id = val.tipo_id || '';
    form.sector_id = val.sector_id || '';
    form.tipoMenu_id = val.tipoMenu_id || '';
    checkResidente();
  } else if (props.mode === 'create') {
    form.dni = '';
    form.nombreCompleto = '';
    form.tipo_id = '';
    form.sector_id = '';
    form.tipoMenu_id = '';
    isResidente.value = false;
  }
}, { immediate: true });

const modalTitle = computed(() => {
  if (props.mode === 'create') return 'Registrar Nuevo Personal';
  if (props.mode === 'edit') return 'Modificar Registro de Personal';
  return 'Confirmar Baja de Personal';
});

const headerIcon = computed(() => {
  if (props.mode === 'create') return 'bi bi-person-plus-fill';
  if (props.mode === 'edit') return 'bi bi-pencil-square';
  return 'bi bi-trash-fill';
});

const submitButtonText = computed(() => {
  if (props.mode === 'create') return 'Registrar Personal';
  if (props.mode === 'edit') return 'Guardar Cambios';
  return 'Sí, Proceder con la Baja';
});

const deleteMessage = computed(() => {
  return `Está a punto de dar de baja a "${props.personaData?.nombreCompleto || ''}". El sistema evaluará dependencias automáticas (si posee registros históricos pasará a estado inactivo, de lo contrario se eliminará definitivamente).`;
});

const checkResidente = () => {
  const selectedType = props.metadata.tipos_personal.find(t => t.id === form.tipo_id);
  if (selectedType && selectedType.nombre.toLowerCase().includes('residente')) {
    isResidente.value = true;
    form.sector_id = '';
  } else {
    isResidente.value = false;
  }
};

const close = () => {
  emit('close');
};

const handleSubmit = () => {
  emit('save', { mode: props.mode, data: { ...form } });
};

// Cerrar con la tecla Escape
const onKeydown = (e) => {
  if (e.key === 'Escape' && props.isOpen) close();
};
onMounted(() => window.addEventListener('keydown', onKeydown));
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown));
</script>

<style scoped>
/* Colores que dependen del tema */
.modal-overlay { background: var(--overlay); }

/* ---------- Apertura / cierre ---------- */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
.modal-fade-enter-active .modal-panel {
  transition: transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.3s ease;
}
.modal-fade-leave-active .modal-panel {
  transition: transform 0.22s ease-in, opacity 0.2s ease;
}
.modal-fade-enter-from .modal-panel {
  transform: translateY(32px) scale(0.92);
  opacity: 0;
}
.modal-fade-leave-to .modal-panel {
  transform: translateY(16px) scale(0.96);
  opacity: 0;
}

/* ---------- Encabezado ---------- */
.hdr-icon { animation: iconSpring 0.7s 0.15s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }
@keyframes iconSpring {
  0%   { transform: scale(0) rotate(-90deg); }
  100% { transform: scale(1) rotate(0); }
}
.close-btn i { display: inline-block; transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
.close-btn:hover i { transform: rotate(90deg) scale(1.1); }
.close-btn:active { transform: scale(0.9); }

/* ---------- Campos del formulario ---------- */
.stagger-in > * {
  animation: fieldIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
}
.stagger-in > *:nth-child(1) { animation-delay: 0.12s; }
.stagger-in > *:nth-child(2) { animation-delay: 0.2s; }
.stagger-in > *:nth-child(3) { animation-delay: 0.28s; }
.stagger-in > *:nth-child(4) { animation-delay: 0.36s; }
.stagger-in > *:nth-child(5) { animation-delay: 0.44s; }
@keyframes fieldIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

.field label { transition: color 0.2s ease, transform 0.2s ease; }
.field:focus-within label { color: var(--accent); transform: translateX(2px); }
.field input:focus,
.field select:focus { transform: translateY(-1px); box-shadow: 0 6px 18px color-mix(in srgb, var(--accent) 8%, transparent); }
.helper { display: block; }

/* ---------- Aviso de baja ---------- */
.warn-box { animation: warnIn 0.6s 0.1s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.warn-icon { animation: warnPulse 1.8s 0.7s ease-in-out infinite; }
@keyframes warnIn {
  0%   { opacity: 0; transform: translateY(16px); }
  55%  { transform: translateX(-5px); }
  75%  { transform: translateX(4px); }
  100% { opacity: 1; transform: translateX(0); }
}
@keyframes warnPulse {
  0%, 100% { transform: scale(1); filter: drop-shadow(0 0 0 rgba(248, 113, 113, 0)); }
  50%      { transform: scale(1.18); filter: drop-shadow(0 0 8px rgba(248, 113, 113, 0.6)); }
}

/* ---------- Botones ---------- */
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }
.btn-submit i { display: inline-block; }
.btn-submit:hover i { animation: iconWiggle 0.6s ease; }
.btn-danger:hover i { animation: shake 0.5s ease; }

.btn-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.45) 50%, transparent 70%);
  transform: translateX(-130%);
  transition: transform 0.7s ease;
  pointer-events: none;
}
.btn-shine:hover::before { transform: translateX(130%); }

@keyframes iconWiggle {
  0%, 100% { transform: rotate(0) scale(1); }
  25% { transform: rotate(-14deg) scale(1.2); }
  50% { transform: rotate(10deg) scale(1.2); }
  75% { transform: rotate(-6deg) scale(1.05); }
}
@keyframes shake {
  0%, 100% { transform: translateX(0) rotate(0); }
  20% { transform: translateX(-2px) rotate(-10deg); }
  40% { transform: translateX(2px) rotate(10deg); }
  60% { transform: translateX(-2px) rotate(-6deg); }
  80% { transform: translateX(2px) rotate(6deg); }
}

/* ---------- Accesibilidad ---------- */
@media (prefers-reduced-motion: reduce) {
  .hdr-icon, .stagger-in > *, .warn-box, .warn-icon,
  .btn-submit:hover i, .btn-danger:hover i { animation: none !important; }
  .modal-fade-enter-active .modal-panel, .modal-fade-leave-active .modal-panel,
  .btn-fx, .field label, .close-btn i { transition: none; }
  .btn-fx:hover, .field input:focus, .field select:focus { transform: none; }
  .btn-shine::before { display: none; }
}
</style>