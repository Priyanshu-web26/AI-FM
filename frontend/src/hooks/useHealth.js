import { useCallback, useEffect, useState } from 'react'
import { getHealth } from '../services/api.js'

export function useHealth() {
  const [state, setState] = useState({ loading: true, data: null })
  const check = useCallback(async () => {
    setState({ loading: true, data: null })
    try {
      setState({ loading: false, data: await getHealth() })
    } catch {
      setState({ loading: false, data: null })
    }
  }, [])
  useEffect(() => { check() }, [check])
  return { ...state, check }
}
