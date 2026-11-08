import { reactive } from 'vue'
import { authApi } from '../api/index.js'

function readSavedUser() {
  try {
    return JSON.parse(localStorage.getItem('user') || 'null')
  } catch {
    localStorage.removeItem('user')
    localStorage.removeItem('token')
    return null
  }
}

const savedUser = readSavedUser()
const state = reactive({
  token: localStorage.getItem('token') || '',
  user: savedUser,
  isNewUser: false,
})

export function useUserStore() {
  function persist(token, user) {
    state.token = token
    state.user = user
    localStorage.setItem('token', token)
    localStorage.setItem('user', JSON.stringify(user))
  }

  async function register(form) {
    const data = await authApi.register(form)
    persist(data.access_token, data.user)
    state.isNewUser = true
    return data
  }

  async function login(form) {
    const data = await authApi.login(form)
    persist(data.access_token, data.user)
    state.isNewUser = !!data.is_new_user
    return data
  }

  function logout() {
    state.token = ''
    state.user = null
    state.isNewUser = false
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return {
    get token() { return state.token },
    get user() { return state.user },
    get isNewUser() { return state.isNewUser },
    set isNewUser(v) { state.isNewUser = v },
    get isLoggedIn() { return !!state.token },
    persist,
    register,
    login,
    logout,
  }
}
