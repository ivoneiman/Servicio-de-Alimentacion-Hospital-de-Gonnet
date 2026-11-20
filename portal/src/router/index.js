import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../stores/authStore';
import AppLayout from '../components/layout/AppLayout.vue';
import HomeView from '../components/layout/HomeView.vue';
import LoginView from '../modules/auth/LoginView.vue';
import PersonnelView from '../modules/personnel/PersonnelView.vue';
import ListDeliveries from '../modules/deliveries/ListDeliveriesView.vue';
import RegisterDeliveries from '../modules/deliveries/RegisterDeliveriesView.vue';
import DeliveriesSummary from '../modules/deliveries/DeliveriesSummaryView.vue';
import MaintenanceView from '../modules/system/MaintenanceView.vue';
import SectorsView from '../modules/sectores/SectorsView.vue';
import SummariesView from '../modules/summaries/SummariesView.vue';
import AuthorizationsView from '../modules/authorizations/AuthorizationsView.vue';
import AuthorizationDetailView from '../modules/authorizations/AuthorizationDetailView.vue';
import ResidentLunchesView from '../modules/authorizations/ResidentLunchesView.vue';
import QuotasView from '../modules/quotas/QuotasView.vue';
import ListAuthMeals from '../modules/authroizedMeals/ListAuthMeals.vue';
import RequestView from '../modules/requests/RequestView.vue'
import RequestFormView from '../modules/requests/RequestFormView.vue'
import NotFoundView from '../modules/errors/NotFoundView.vue';
import AccessDeniedView from '../modules/errors/AccessDeniedView.vue';

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { title: 'Iniciar Sesión' }
  },
  {
    path: '/',
    component: AppLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'home',
        component: HomeView, 
        meta: {
          title: 'Tablero General',
          rol: ['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor']
        }
      },
      {
        path: 'personnel',
        name: 'personnel',
        component: PersonnelView,
        meta: { 
          title: 'Gestión de Personal',
          roles: ['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor'] 
        }
      },
      {
        path: 'deliveries',
        name: 'deliveries-list',
        component: ListDeliveries,
        meta: {
          title: 'Listado de Entregas',
          roles: ['Sector Comedor','Servicio de Alimentación'],
        }
      },
      {
        path: 'deliveries/register',
        name: 'deliveries-register',
        component: RegisterDeliveries,
        meta:{
          title: 'Registrar una nueva entrega',
          roles: ['Sector Comedor']
        }
      },
      {
        path: 'deliveries/summary',
        name: 'deliveries-summary',
        component: DeliveriesSummary,
        meta:{
          title: 'Resumen de entregas',
          roles: ['Servicio de Alimentación', 'Sector Comedor']
        }
      },
      {
        path: 'authorized-meals',
        name: 'authorized-meals',
        component: ListAuthMeals,
        meta: {
          title: 'Solicitudes autorizadas',
          roles: ['Servicio de Alimentación', 'Sector Comedor']
        }
      },
      // Resto de rutas
      // Módulo de Sectores
      {
        path: 'sectors',
        name: 'sectors',
        component: SectorsView,
        meta: { title: 'Gestión de Sectores', 
          roles: ['Servicio de Alimentación', 'Sector Comedor']
        }
      },
      // Módulo de Cupos: la vista y la API comprueban los permisos por acción.
      {
        path: 'quotas',
        name: 'quotas',
        component: QuotasView,
        meta: {
          title: 'Cupos por Sector',
          roles: ['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor']
        }
      },
      // Módulo de Resúmenes y Reportes
      {
        path: 'summaries',
        name: 'summaries',
        component: SummariesView,
        meta: { title: 'Resúmenes y Métricas',
          roles: ['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor']
         }
      },
      // Módulo de Autorizaciones
      {
        path: 'authorizations',
        name: 'authorizations',
        component: AuthorizationsView,
        meta: {
          requiresAuth: true,
          title: 'Autorización de Pedidos',
          roles: ['Servicio de Alimentación'] 
        }
      },
      {
        path: 'authorizations/:id',
        name: 'authorization-detail',
        component: AuthorizationDetailView,
        props: (route) => ({ id: Number(route.params.id) }),
        meta: { 
          requiresAuth: true,
          title: 'Detalle de Autorización',
          roles: ['Servicio de Alimentación'] }, 
      },
      // Almuerzos de Residentes
      {
        path: 'resident-lunches',
        name: 'resident-lunches',
        component: ResidentLunchesView,
        meta: {
          requiresAuth: true,
          title: 'Almuerzos de Residentes',
          roles: ['Servicio de Alimentación'] 
        }
      },
      {
        path: 'requests',
        name: 'requests',
        component: RequestView,
        meta: {
          title: 'Pedidos del sector',
          roles: ['Servicio de Alimentación', 'Jefe de Servicio']
        }
      },
      {
        path: 'requests/new',
        name: 'request-new',
        component: RequestFormView,
        meta: {
          title: 'Crear pedido',
          roles: ['Jefe de Servicio']
        }
      },
      {
        path: 'requests/:id/edit',
        name: 'request-edit',
        component: RequestFormView,
        props: route => ({
          requestId: Number(route.params.id)
        }),
        meta: {
          title: 'Editar pedido',
          roles: ['Servicio de Alimentación', 'Jefe de Servicio']
        }
      },
      //rutas de errores
      {
        path: 'acceso-denegado',
        name: 'forbidden',
        component: AccessDeniedView,
        meta: { title: 'Acceso Denegado' ,
          rol: ['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor']
        }
      }
    ]
  },
  { //para el mantenimiento del frontend
    path: '/maintenance',
    name: 'maintenance',
    component: MaintenanceView,
    meta: { title: 'Sistema en Mantenimiento' }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: NotFoundView,
    meta: { title: 'Página No Encontrada' }
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();
  
  // Cambiar el título de la pestaña del navegador dinámicamente
  document.title = `${to.meta.title || 'Gestión Hospital'} - Hospital`;

  // 1. Si la ruta requiere autenticación y el usuario NO está logueado
  if (to.matched.some((record) => record.meta.requiresAuth) && !authStore.isAuthenticated) {
    return next({ name: 'login', query: { redirect: to.fullPath } });
  }

  // 2. Si el usuario ya está logueado e intenta ir al login, lo mandamos al inicio
  if (to.name === 'login' && authStore.isAuthenticated) {
    return next({ name: 'home' });
  }

  // 3. Si requiere un rol específico y el usuario no lo posee
  const allowedRoles = to.meta.rol || to.meta.roles;
  if (allowedRoles && !allowedRoles.includes(authStore.userRole)) {
    return next({ name: 'forbidden' });
  }

  next();
});

export default router;
