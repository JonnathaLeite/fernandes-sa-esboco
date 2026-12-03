<?php
/**
 * Lista curta de artigos (Home e "Leia também").
 *
 * Argumentos: quantidade (int) e excluir (ID de post a deixar de fora).
 *
 * @package FernandesSa
 */

$fs_consulta = new WP_Query(
	array(
		'posts_per_page'      => isset( $args['quantidade'] ) ? (int) $args['quantidade'] : 3,
		'post__not_in'        => isset( $args['excluir'] ) ? array( (int) $args['excluir'] ) : array(),
		'ignore_sticky_posts' => true,
	)
);

if ( $fs_consulta->have_posts() ) {
	while ( $fs_consulta->have_posts() ) {
		$fs_consulta->the_post();
		get_template_part( 'partes/cartao-artigo' );
	}
	wp_reset_postdata();
} else {
	echo '<p>Em breve, novos artigos.</p>';
}
