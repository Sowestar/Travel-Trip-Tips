
console.log('🧹 Nettoyage du localStorage...');
localStorage.removeItem('user_session');
localStorage.removeItem('triptease_session');
localStorage.removeItem('triptease_destination');
localStorage.removeItem('user_profile');
localStorage.removeItem('premium_status');
localStorage.removeItem('user_credits');
localStorage.removeItem('search_history');
localStorage.removeItem('favorites');
localStorage.clear();
console.log('✅ localStorage nettoyé !');
console.log('🔄 Rechargement de la page...');
window.location.reload();

