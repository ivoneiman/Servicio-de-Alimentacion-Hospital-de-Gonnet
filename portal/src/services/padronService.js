import api from './api';

// Conecta con el backend para consultar el padrón de AFIP. Devuelve { dni, nombre, apellido }.
export default {
  // Devuelve { dni, nombre, apellido }
  async buscarPorDni(dni) {
    const { data } = await api.get(`/padron/${dni}`);
    return data;
  },
};