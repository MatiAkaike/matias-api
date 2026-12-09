// CloudFront Function (viewer-request) de la ruta /api/* de www.akaike.lat: pone la IP real
// del visitante en x-ip-visitante, pisando lo que el navegador haya mandado con ese nombre.
// La API solo la cree si llega con la cabecera secreta que CloudFront agrega al origen.
function handler(event) {
  event.request.headers['x-ip-visitante'] = { value: event.viewer.ip };
  return event.request;
}
