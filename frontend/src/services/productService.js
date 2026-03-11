import axios from "axios";

const API = "http://127.0.0.1:8000/api/products";

export const searchProducts = async (query) => {

  const response = await axios.get(`${API}/search/?q=${query}`);

  return response.data;

};