import { reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

export default {
  name: 'LoginView',
  components: { RouterLink },
  setup() {
    const store = useUserStore()
    const router = useRouter()
    const route = useRoute()
    const error = ref('')
    const form = reactive({ email: '', password: '' })

    const submit = async () => {
      error.value = ''
      try {
        const data = await store.login(form)
        const redirect = route.query.redirect || '/'
        router.push(data.is_new_user ? '/preferences' : String(redirect))
      } catch (e) {
        error.value = e.message
      }
    }

    return { form, error, submit }
  },
  template: `
    <div class="container narrow">
      <section class="card panel">
        <h1 class="page-title">Welcome Back</h1>
        <p class="muted">Sign in to your account, or create one to get started.</p>
        <form @submit.prevent="submit">
          <label>Email<input v-model="form.email" type="email" required /></label>
          <label>Password<input v-model="form.password" type="password" required minlength="6" /></label>
          <p v-if="error" class="error">{{ error }}</p>
          <button class="btn btn-primary" type="submit">Sign in</button>
        </form>
        <p class="muted foot">New here? <RouterLink to="/register">Register</RouterLink></p>
      </section>
    </div>
  `,
}
