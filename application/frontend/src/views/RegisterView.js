import { reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

export default {
  name: 'RegisterView',
  components: { RouterLink },
  setup() {
    const store = useUserStore()
    const router = useRouter()
    const error = ref('')
    const form = reactive({ username: '', email: '', password: '' })

    const submit = async () => {
      error.value = ''
      try {
        await store.register(form)
        router.push('/preferences')
      } catch (e) {
        error.value = e.message
      }
    }

    return { form, error, submit }
  },
  template: `
    <div class="container narrow">
      <section class="card panel">
        <h1 class="page-title">Create an Account</h1>
        <p class="muted">Create an account, then choose your favorite cuisines.</p>
        <form @submit.prevent="submit">
          <label>Username<input v-model="form.username" required minlength="2" /></label>
          <label>Email<input v-model="form.email" type="email" required /></label>
          <label>Password<input v-model="form.password" type="password" required minlength="6" /></label>
          <p v-if="error" class="error">{{ error }}</p>
          <button class="btn btn-primary" type="submit">Register & Continue</button>
        </form>
        <p class="muted foot">Already have an account? <RouterLink to="/login">Sign in</RouterLink></p>
      </section>
    </div>
  `,
}
